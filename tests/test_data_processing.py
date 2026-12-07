"""Tests for CSV data cleaning, validation, duplicate detection, and feature engineering."""

import pandas as pd

from modules.data_processing import clean_and_validate_dataset, generate_synthetic_demo_dataset


def test_synthetic_demo_dataset_generation():
    df = generate_synthetic_demo_dataset(n_samples=50, seed=42)
    assert len(df) == 50
    assert df.shape[1] == 17
    assert df["percentage"].between(0, 100).all()


def test_cleaning_detects_duplicates_invalid_rows_and_not_sure():
    base = generate_synthetic_demo_dataset(n_samples=5, seed=7)
    # Inject a duplicate row
    dup = base.iloc[[0]].copy()
    # Inject an invalid percentage row
    bad = base.iloc[[1]].copy()
    bad["percentage"] = 140.0
    # Inject "Not sure" attendance
    not_sure = base.iloc[[2]].copy()
    not_sure["attendance"] = "Not sure"

    raw = pd.concat([base, dup, bad, not_sure], ignore_index=True)
    raw_snapshot = raw.copy(deep=True)

    cleaned, invalid_df, summary = clean_and_validate_dataset(raw)

    # Original DataFrame must remain untouched
    pd.testing.assert_frame_equal(raw, raw_snapshot)

    assert summary["column_validation_ok"] is True
    assert summary["total_records"] == 8
    assert summary["duplicate_rows"] >= 1
    assert len(invalid_df) == 1
    assert cleaned["attendance"].isna().sum() >= 1


def test_missing_required_columns_fails_gracefully():
    bad_df = pd.DataFrame({"course": ["MCA"], "percentage": [70.0]})
    cleaned, _, summary = clean_and_validate_dataset(bad_df)
    assert cleaned.empty
    assert summary["column_validation_ok"] is False
    assert len(summary["missing_required_columns"]) > 0
