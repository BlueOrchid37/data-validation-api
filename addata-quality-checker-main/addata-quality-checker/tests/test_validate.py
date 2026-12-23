import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate import validate  # noqa: E402

TODAY = date(2026, 11, 25)
COLUMNS = ["ad_id", "advertiser", "brand", "category", "media_channel",
           "market", "ad_date", "creative_title", "spend"]


def make_df(**overrides):
    """One valid row, with any fields overridden."""
    row = {"ad_id": "AD1", "advertiser": "NovaMotors", "brand": "Nova Spark", "category": "Automotive",
           "media_channel": "TV", "market": "Kolkata", "ad_date": "2026-03-15",
           "creative_title": "Nova Spark - New Launch", "spend": "100000"}
    row.update(overrides)
    return pd.DataFrame([row], columns=COLUMNS)


def run(df):
    return validate(df, today=TODAY)


def test_valid_row_passes():
    clean, rejected, stats = run(make_df())
    assert len(clean) == 1 and len(rejected) == 0 and stats["error_rate_pct"] == 0.0


def test_missing_required_field_is_rejected():
    _, rejected, _ = run(make_df(advertiser=""))
    assert "Missing required field: advertiser" in rejected.iloc[0]["reject_reason"]


def test_channel_variants_are_standardised():
    for messy in ["tv", " Television ", "T.V."]:
        clean, rejected, _ = run(make_df(media_channel=messy))
        assert len(rejected) == 0
        assert clean.iloc[0]["media_channel"] == "TV"


def test_unknown_channel_is_rejected():
    _, rejected, _ = run(make_df(media_channel="Digitl"))
    assert "Unknown media channel" in rejected.iloc[0]["reject_reason"]


def test_invalid_date_is_rejected():
    for bad in ["2025-02-30", "31/13/2025", "yesterday"]:
        _, rejected, _ = run(make_df(ad_date=bad))
        assert "Invalid date" in rejected.iloc[0]["reject_reason"]


def test_future_date_is_rejected():
    _, rejected, _ = run(make_df(ad_date="2027-03-15"))
    assert "Future date" in rejected.iloc[0]["reject_reason"]


def test_date_format_is_normalised():
    clean, _, stats = run(make_df(ad_date="15-03-2026"))
    assert clean.iloc[0]["ad_date"] == "2026-03-15"
    assert stats["fix_counts"]["Normalised date format"] == 1


def test_negative_and_non_numeric_spend_are_rejected():
    _, rej_neg, _ = run(make_df(spend="-250000"))
    _, rej_text, _ = run(make_df(spend="N/A"))
    assert "Negative spend" in rej_neg.iloc[0]["reject_reason"]
    assert "Invalid spend" in rej_text.iloc[0]["reject_reason"]


def test_commas_in_spend_are_fixed():
    clean, rejected, _ = run(make_df(spend="12,50,000"))
    assert len(rejected) == 0
    assert clean.iloc[0]["spend"] == 1250000.0


def test_duplicate_ad_id_keeps_first_and_rejects_rest():
    df = pd.concat([make_df(), make_df()], ignore_index=True)
    clean, rejected, _ = run(df)
    assert len(clean) == 1 and len(rejected) == 1
    assert "Duplicate ad_id" in rejected.iloc[0]["reject_reason"]
    assert rejected.iloc[0]["source_row"] == 3  # header is line 1, so second data row is line 3


def test_clean_output_passes_validation_again():
    df = pd.concat([make_df(media_channel="tv", ad_date="15-03-2026", spend="1,00,000"),
                    make_df(ad_id="AD2")], ignore_index=True)
    clean, _, _ = run(df)
    clean_again = clean.astype(str)
    _, rejected_again, _ = run(clean_again)
    assert len(rejected_again) == 0
