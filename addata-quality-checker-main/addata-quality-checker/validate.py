"""
validate.py

Rule-based data-quality checks for advertising records.

For every row the script:
  1. checks required fields are present
  2. standardises media-channel names (and rejects unknown ones)
  3. checks dates are real, parseable and not in the future
  4. checks spend is a non-negative number
  5. rejects duplicate ad_ids
Rows that pass go to output/clean_ads.csv. Rows that fail go to output/rejected_ads.csv
with the reason(s). A quality report is written to output/quality_report.md.
"""
from collections import Counter
from datetime import date, datetime
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "data" / "ads_raw.csv"
OUT_DIR = BASE_DIR / "output"

REQUIRED_FIELDS = ["ad_id", "advertiser", "brand", "media_channel", "ad_date", "spend"]

# Lower-case spelling -> standard channel name
CHANNEL_MAP = {
    "tv": "TV", "television": "TV", "t.v.": "TV",
    "radio": "Radio",
    "print": "Print", "newspaper": "Print",
    "digital": "Digital", "online": "Digital",
    "outdoor": "Outdoor", "ooh": "Outdoor", "out-of-home": "Outdoor",
    "social": "Social", "social media": "Social",
}

# First format is the standard (ISO); the others are accepted and converted.
DATE_FORMATS = ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"]


def parse_date(raw, today):
    """Return (iso_date, problem, was_reformatted)."""
    for position, fmt in enumerate(DATE_FORMATS):
        try:
            parsed = datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
        if parsed > today:
            return None, "Future date", False
        return parsed.isoformat(), None, position != 0
    return None, "Invalid date", False


def parse_spend(raw):
    """Return (amount, problem, commas_removed)."""
    try:
        amount = float(raw.replace(",", ""))
    except ValueError:
        return None, "Invalid spend", False
    if amount < 0:
        return None, "Negative spend", False
    return amount, None, "," in raw


def validate(df, today=None):
    """Validate a DataFrame of raw rows. Returns (clean_df, rejected_df, stats)."""
    today = today or date.today()
    seen_ids = set()
    clean_rows, rejected_rows = [], []
    rule_counts, fix_counts = Counter(), Counter()

    for position, raw_row in df.iterrows():
        source_row = position + 2  # line number in the CSV (line 1 is the header)
        record = {col: str(raw_row[col]).strip() for col in df.columns}
        reasons = []

        if any(str(raw_row[col]) != str(raw_row[col]).strip() for col in df.columns):
            fix_counts["Trimmed extra whitespace"] += 1

        # 1. Required fields
        for field in REQUIRED_FIELDS:
            if not record[field]:
                reasons.append(f"Missing required field: {field}")

        # 2. Media channel
        if record["media_channel"]:
            standard = CHANNEL_MAP.get(record["media_channel"].lower())
            if standard is None:
                reasons.append(f"Unknown media channel: {record['media_channel']}")
            elif standard != record["media_channel"]:
                fix_counts["Standardised channel name"] += 1
                record["media_channel"] = standard

        # 3. Date
        if record["ad_date"]:
            iso, problem, reformatted = parse_date(record["ad_date"], today)
            if problem:
                reasons.append(f"{problem}: {record['ad_date']}")
            else:
                record["ad_date"] = iso
                if reformatted:
                    fix_counts["Normalised date format"] += 1

        # 4. Spend
        if record["spend"]:
            amount, problem, commas = parse_spend(record["spend"])
            if problem:
                reasons.append(f"{problem}: {record['spend']}")
            else:
                record["spend"] = amount
                if commas:
                    fix_counts["Removed commas from spend"] += 1

        # 5. Duplicate ad_id (first occurrence wins)
        if record["ad_id"]:
            if record["ad_id"] in seen_ids:
                reasons.append(f"Duplicate ad_id: {record['ad_id']}")
            seen_ids.add(record["ad_id"])

        if reasons:
            rejected = {col: raw_row[col] for col in df.columns}
            rejected["source_row"] = source_row
            rejected["reject_reason"] = "; ".join(reasons)
            rejected_rows.append(rejected)
            for reason in reasons:
                rule_counts[reason.split(":")[0]] += 1
        else:
            clean_rows.append(record)

    clean_df = pd.DataFrame(clean_rows, columns=df.columns)
    rejected_df = pd.DataFrame(rejected_rows, columns=list(df.columns) + ["source_row", "reject_reason"])
    total = len(df)
    stats = {
        "total_rows": total,
        "clean_rows": len(clean_df),
        "rejected_rows": len(rejected_df),
        "error_rate_pct": round(100 * len(rejected_df) / total, 1) if total else 0.0,
        "rule_counts": dict(rule_counts),
        "fix_counts": dict(fix_counts),
    }
    return clean_df, rejected_df, stats


def build_report(stats, recheck_errors):
    lines = [
        "# Data Quality Report",
        "",
        f"Run date: {date.today().isoformat()}",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Rows received | {stats['total_rows']} |",
        f"| Rows passed | {stats['clean_rows']} |",
        f"| Rows rejected | {stats['rejected_rows']} |",
        f"| Rejection (error) rate | {stats['error_rate_pct']}% |",
        f"| Errors found when re-validating the clean file | {recheck_errors} |",
        "",
        "## Rejections by rule",
        "",
        "| Rule | Count |",
        "|---|---|",
    ]
    for rule, count in sorted(stats["rule_counts"].items(), key=lambda x: -x[1]):
        lines.append(f"| {rule} | {count} |")
    lines += ["", "## Auto-corrections (fixed, not rejected)", "", "| Fix | Count |", "|---|---|"]
    for fix, count in sorted(stats["fix_counts"].items(), key=lambda x: -x[1]):
        lines.append(f"| {fix} | {count} |")
    return "\n".join(lines) + "\n"


def main():
    OUT_DIR.mkdir(exist_ok=True)
    # keep_default_na=False so blanks stay "" and text like "N/A" is not silently turned into NaN
    raw = pd.read_csv(RAW_PATH, dtype=str, keep_default_na=False)
    clean_df, rejected_df, stats = validate(raw)

    clean_path = OUT_DIR / "clean_ads.csv"
    clean_df.to_csv(clean_path, index=False)
    rejected_df.to_csv(OUT_DIR / "rejected_ads.csv", index=False)

    # Self-check: a clean file must pass the same rules with zero rejections.
    recheck = pd.read_csv(clean_path, dtype=str, keep_default_na=False)
    _, recheck_rejects, _ = validate(recheck)

    (OUT_DIR / "quality_report.md").write_text(build_report(stats, len(recheck_rejects)))
    print(f"Validated {stats['total_rows']} rows: {stats['clean_rows']} passed, "
          f"{stats['rejected_rows']} rejected ({stats['error_rate_pct']}% error rate)")
    print(f"Re-validating the clean file found {len(recheck_rejects)} errors")


if __name__ == "__main__":
    main()
