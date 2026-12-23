"""
load_and_query.py

Loads the validated data into a SQLite database and runs the SQL analysis in sql/queries.sql.
Tables created: ads (clean rows), rejects, reject_reasons, dim_channel.
Results are printed and saved to output/analysis_results.md.
"""
import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "output"
DB_PATH = OUT_DIR / "ads.db"
QUERY_FILE = BASE_DIR / "sql" / "queries.sql"

CHANNEL_TYPES = {
    "TV": "Traditional", "Radio": "Traditional", "Print": "Traditional", "Outdoor": "Traditional",
    "Digital": "Digital", "Social": "Digital",
}


def build_database(conn):
    clean = pd.read_csv(OUT_DIR / "clean_ads.csv")
    rejects = pd.read_csv(OUT_DIR / "rejected_ads.csv")

    # One row per (rejected row, rule) so rejection reasons can be counted with SQL
    reason_rows = [
        {"source_row": row.source_row, "rule": part.split(":")[0]}
        for row in rejects.itertuples()
        for part in row.reject_reason.split("; ")
    ]
    dim_channel = pd.DataFrame(
        [{"channel": c, "channel_type": t} for c, t in CHANNEL_TYPES.items()]
    )

    clean.to_sql("ads", conn, if_exists="replace", index=False)
    rejects.to_sql("rejects", conn, if_exists="replace", index=False)
    pd.DataFrame(reason_rows).to_sql("reject_reasons", conn, if_exists="replace", index=False)
    dim_channel.to_sql("dim_channel", conn, if_exists="replace", index=False)


def load_queries(path):
    queries, name, buffer = {}, None, []
    for line in Path(path).read_text().splitlines():
        if line.startswith("-- name:"):
            if name:
                queries[name] = "\n".join(buffer).strip()
            name, buffer = line.split(":", 1)[1].strip(), []
        elif name:
            buffer.append(line)
    if name:
        queries[name] = "\n".join(buffer).strip()
    return queries


def main():
    OUT_DIR.mkdir(exist_ok=True)
    report = ["# SQL Analysis Results", ""]
    with sqlite3.connect(DB_PATH) as conn:
        build_database(conn)
        for name, sql in load_queries(QUERY_FILE).items():
            result = pd.read_sql_query(sql, conn)
            text = result.to_string(index=False) if len(result) else "(no rows - check passed)"
            print(f"\n== {name} ==\n{text}")
            report += [f"## {name}", "", "```", text, "```", ""]
    (OUT_DIR / "analysis_results.md").write_text("\n".join(report))
    print(f"\nSaved results to {(OUT_DIR / 'analysis_results.md').relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
