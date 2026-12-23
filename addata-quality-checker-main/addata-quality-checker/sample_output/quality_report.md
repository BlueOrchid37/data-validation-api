# Data Quality Report

Run date: 2026-11-25

| Metric | Value |
|---|---|
| Rows received | 500 |
| Rows passed | 465 |
| Rows rejected | 35 |
| Rejection (error) rate | 7.0% |
| Errors found when re-validating the clean file | 0 |

## Rejections by rule

| Rule | Count |
|---|---|
| Future date | 5 |
| Missing required field | 5 |
| Invalid spend | 5 |
| Unknown media channel | 5 |
| Invalid date | 5 |
| Duplicate ad_id | 5 |
| Negative spend | 5 |

## Auto-corrections (fixed, not rejected)

| Fix | Count |
|---|---|
| Trimmed extra whitespace | 19 |
| Removed commas from spend | 19 |
| Normalised date format | 19 |
| Standardised channel name | 19 |
