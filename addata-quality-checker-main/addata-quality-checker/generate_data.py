"""
generate_data.py

Creates a SYNTHETIC advertising dataset (data/ads_raw.csv) and deliberately injects
the kinds of data-quality problems a data-operations team has to catch:
missing fields, duplicate IDs, messy channel names, bad dates and bad spend values.

All advertisers and brands are fictional. No real data is used.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
N_ROWS = 500
BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "data" / "ads_raw.csv"

ADVERTISERS = {
    "NovaMotors": ("Automotive", ["Nova Spark", "Nova Trail"]),
    "BrightHome": ("Retail", ["BrightHome Sale", "BrightHome Decor"]),
    "FreshBite Foods": ("Food", ["FreshBite Snacks", "FreshBite Noodles"]),
    "SwiftTel": ("Telecom", ["SwiftTel 5G", "SwiftTel Fiber"]),
    "UrbanCart": ("Retail", ["UrbanCart Festive", "UrbanCart Fresh"]),
    "GlowCare": ("FMCG", ["GlowCare Soap", "GlowCare Shampoo"]),
    "TrueSound": ("Electronics", ["TrueSound Buds", "TrueSound Speaker"]),
    "GreenLeaf Energy": ("Energy", ["GreenLeaf Solar"]),
}
CHANNELS = ["TV", "Radio", "Print", "Digital", "Outdoor", "Social"]
MARKETS = ["Kolkata", "Mumbai", "Delhi", "Chennai", "Bengaluru"]
THEMES = ["Festive Offer", "New Launch", "Monsoon Sale", "Year-End Deal"]

# Messy spellings the validator can safely fix.
CHANNEL_VARIANTS = {
    "TV": ["tv", "Television", "T.V."],
    "Radio": ["radio "],
    "Print": ["PRINT", "Newspaper"],
    "Digital": ["online"],
    "Outdoor": ["OOH"],
    "Social": ["social media"],
}

HEADER = ["ad_id", "advertiser", "brand", "category", "media_channel",
          "market", "ad_date", "creative_title", "spend"]

# Problems the validator must REJECT, and ones it can auto-correct.
HARD_ISSUES = ["missing_field", "duplicate_id", "bad_date", "future_date",
               "negative_spend", "bad_spend", "unknown_channel"]
FIXABLE_ISSUES = ["comma_spend", "date_format", "channel_variant", "whitespace"]


def make_clean_row(i: int) -> dict:
    advertiser = random.choice(list(ADVERTISERS))
    category, brands = ADVERTISERS[advertiser]
    brand = random.choice(brands)
    ad_date = date(2025, 1, 1) + timedelta(days=random.randint(0, 668))
    return {
        "ad_id": f"AD{1000 + i}",
        "advertiser": advertiser,
        "brand": brand,
        "category": category,
        "media_channel": random.choice(CHANNELS),
        "market": random.choice(MARKETS),
        "ad_date": ad_date.isoformat(),
        "creative_title": f"{brand} - {random.choice(THEMES)}",
        "spend": str(random.randint(10, 500) * 10_000),
    }


def inject_issue(rows: list, index: int, issue: str) -> None:
    row = rows[index]
    if issue == "missing_field":
        row[random.choice(["advertiser", "brand", "media_channel", "ad_date", "spend"])] = ""
    elif issue == "duplicate_id":
        row["ad_id"] = rows[random.randint(0, max(index - 1, 0))]["ad_id"]
    elif issue == "bad_date":
        row["ad_date"] = random.choice(["31/13/2025", "2025-02-30", "yesterday"])
    elif issue == "future_date":
        row["ad_date"] = "2027-03-15"
    elif issue == "negative_spend":
        row["spend"] = "-250000"
    elif issue == "bad_spend":
        row["spend"] = random.choice(["N/A", "abc", "TBD"])
    elif issue == "unknown_channel":
        row["media_channel"] = random.choice(["Digitl", "Podcast??", "Telev"])
    elif issue == "comma_spend":
        row["spend"] = f"{int(row['spend']):,}"
    elif issue == "date_format":
        y, m, d = row["ad_date"].split("-")
        row["ad_date"] = f"{d}-{m}-{y}"
    elif issue == "channel_variant":
        row["media_channel"] = random.choice(CHANNEL_VARIANTS[row["media_channel"]])
    elif issue == "whitespace":
        row["advertiser"] = f"  {row['advertiser']} "


def main() -> None:
    random.seed(SEED)
    rows = [make_clean_row(i) for i in range(N_ROWS)]

    indexes = random.sample(range(5, N_ROWS), 110)      # skip first rows so duplicates have a source
    hard, fixable = indexes[:35], indexes[35:]
    for n, idx in enumerate(hard):
        inject_issue(rows, idx, HARD_ISSUES[n % len(HARD_ISSUES)])
    for n, idx in enumerate(fixable):
        inject_issue(rows, idx, FIXABLE_ISSUES[n % len(FIXABLE_ISSUES)])

    RAW_PATH.parent.mkdir(exist_ok=True)
    with open(RAW_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {N_ROWS} synthetic rows -> {RAW_PATH.relative_to(BASE_DIR)}")
    print(f"  injected {len(hard)} rows with errors to reject, "
          f"{len(fixable)} rows with problems that can be auto-corrected")


if __name__ == "__main__":
    main()
