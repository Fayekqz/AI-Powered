"""Module 2: Data Cleaning, Validation, Feature Engineering, and Synthetic Demo Generator."""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from config.settings import (
    ATTENDANCE_MAP,
    BINARY_MAP,
    INTERNET_MAP,
    MOBILE_USAGE_MAP,
    SLEEP_HOURS_MAP,
    STUDY_HOURS_MAP,
    SURVEY_COLUMNS,
    SURVEY_QUESTIONS,
    TRAVEL_TIME_MAP,
    YEAR_MAP,
)

REQUIRED_COLUMNS = [q["id"] for q in SURVEY_QUESTIONS if q["required"]]
ALLOWED_OPTIONS_MAP = {
    q["id"]: set(q["options"]) for q in SURVEY_QUESTIONS if q["type"] in {"select", "likert"}
}


def validate_csv_columns(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """Check whether all required survey columns are present in the uploaded DataFrame."""
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    return (len(missing) == 0, missing)


def _normalize_str(val: Any) -> Optional[str]:
    if pd.isna(val):
        return None
    s = str(val).strip()
    return s if s != "" else None


def clean_and_validate_dataset(raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Validate and clean a survey DataFrame without mutating the original source DataFrame.

    Returns:
        (cleaned_valid_df, invalid_rows_df, quality_summary)
    """
    source_copy = raw_df.copy(deep=True)
    source_copy.columns = [str(c).strip() for c in source_copy.columns]

    total_records = len(source_copy)
    total_columns = len(source_copy.columns)

    cols_ok, missing_cols = validate_csv_columns(source_copy)
    if not cols_ok:
        summary = {
            "column_validation_ok": False,
            "missing_required_columns": missing_cols,
            "total_records": total_records,
            "total_columns": total_columns,
            "missing_values": int(source_copy.isna().sum().sum()),
            "duplicate_rows": int(source_copy.duplicated().sum()),
            "valid_records": 0,
            "invalid_records": total_records,
            "missing_by_column": source_copy.isna().sum().to_dict(),
            "validation_errors": [f"Missing required columns: {', '.join(missing_cols)}"],
        }
        return pd.DataFrame(), source_copy, summary

    # Ensure optional columns exist
    for opt_col, default_val in [("gender", "Prefer not to say"), ("scholarship", "Prefer not to say")]:
        if opt_col not in source_copy.columns:
            source_copy[opt_col] = default_val

    # Detect exact duplicate rows before deduplication
    duplicate_mask = source_copy.duplicated(keep="first")
    duplicate_count = int(duplicate_mask.sum())

    # Convert "Not sure" in attendance to missing (NaN)
    working = source_copy.copy(deep=True)
    if "attendance" in working.columns:
        working["attendance"] = working["attendance"].replace(
            {"Not sure": np.nan, "not sure": np.nan, "Not Sure": np.nan}
        )

    missing_values_total = int(working.isna().sum().sum())
    missing_by_column = {k: int(v) for k, v in working.isna().sum().to_dict().items()}

    # Drop duplicates for cleaned output
    working = working.loc[~duplicate_mask].copy()

    valid_indices: List[Any] = []
    invalid_indices: List[Any] = []
    row_errors: List[str] = []

    for idx, row in working.iterrows():
        reasons: List[str] = []

        # Validate required non-null fields (attendance may be NaN if "Not sure")
        for col in REQUIRED_COLUMNS:
            if col == "attendance":
                continue
            if pd.isna(row.get(col)) or str(row.get(col)).strip() == "":
                reasons.append(f"{col} missing")

        # Validate percentage between 0 and 100
        pct_val = pd.to_numeric(row.get("percentage"), errors="coerce")
        if pd.isna(pct_val) or pct_val < 0.0 or pct_val > 100.0:
            reasons.append("percentage out of [0, 100]")

        # Validate categorical allowed options
        for col, allowed in ALLOWED_OPTIONS_MAP.items():
            val = row.get(col)
            if pd.isna(val):
                continue
            if col in {"family_support", "revision_frequency", "motivation"}:
                try:
                    num = int(float(val))
                    if num not in allowed:
                        reasons.append(f"{col} not in 1..5")
                except (TypeError, ValueError):
                    reasons.append(f"{col} invalid integer")
            else:
                s_val = _normalize_str(val)
                # Allow hyphen/en-dash flexibility in CSVs
                if s_val not in allowed:
                    normalized_dash = s_val.replace("-", "–") if s_val else s_val
                    if normalized_dash not in allowed:
                        reasons.append(f"{col} invalid option '{s_val}'")
                    else:
                        working.at[idx, col] = normalized_dash

        if reasons:
            invalid_indices.append(idx)
            if len(row_errors) < 25:
                row_errors.append(f"Row {idx}: " + "; ".join(reasons))
        else:
            valid_indices.append(idx)

    cleaned_df = working.loc[valid_indices].copy()
    invalid_df = working.loc[invalid_indices].copy()

    if not cleaned_df.empty:
        cleaned_df["percentage"] = pd.to_numeric(cleaned_df["percentage"], errors="coerce").round(2)
        for likert_col in ["family_support", "revision_frequency", "motivation"]:
            cleaned_df[likert_col] = pd.to_numeric(cleaned_df[likert_col], errors="coerce").astype(int)
        cleaned_df["gender"] = cleaned_df["gender"].fillna("Prefer not to say")
        cleaned_df["scholarship"] = cleaned_df["scholarship"].fillna("Prefer not to say")
        cleaned_df = engineer_numeric_features(cleaned_df)

    summary = {
        "column_validation_ok": True,
        "missing_required_columns": [],
        "total_records": total_records,
        "total_columns": total_columns,
        "missing_values": missing_values_total,
        "duplicate_rows": duplicate_count,
        "valid_records": len(cleaned_df),
        "invalid_records": len(invalid_df) + duplicate_count,
        "missing_by_column": missing_by_column,
        "validation_errors": row_errors,
    }
    return cleaned_df, invalid_df, summary


def engineer_numeric_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add numerical encodings for ordinal ranges and binary fields without altering raw columns."""
    out = df.copy()
    if out.empty:
        return out

    out["study_hours_num"] = out["study_hours"].map(STUDY_HOURS_MAP)
    out["attendance_num"] = out["attendance"].map(ATTENDANCE_MAP)
    out["sleep_hours_num"] = out["sleep_hours"].map(SLEEP_HOURS_MAP)
    out["mobile_usage_num"] = out["mobile_usage"].map(MOBILE_USAGE_MAP)
    out["travel_time_num"] = out["travel_time"].map(TRAVEL_TIME_MAP)
    out["internet_num"] = out["reliable_internet"].map(INTERNET_MAP)
    out["part_time_job_num"] = out["part_time_job"].map(BINARY_MAP)
    out["coaching_tuition_num"] = out["coaching_tuition"].map(BINARY_MAP)
    out["year_num"] = out["year_of_study"].map(YEAR_MAP)
    return out


def generate_synthetic_demo_dataset(n_samples: int = 120, seed: int = 42) -> pd.DataFrame:
    """
    Generate a clearly-labelled synthetic demonstration dataset modeled on Indian college
    survey distributions. Intended ONLY for demo/testing when genuine survey responses
    are not yet collected.
    """
    rng = np.random.default_rng(seed)

    courses = rng.choice(["MCA", "BCA", "BSc", "BCom", "BA", "Other"], size=n_samples, p=[0.35, 0.25, 0.15, 0.12, 0.08, 0.05])
    years = rng.choice(["1st", "2nd", "3rd", "4th"], size=n_samples, p=[0.30, 0.35, 0.25, 0.10])
    genders = rng.choice(["Male", "Female", "Prefer not to say"], size=n_samples, p=[0.50, 0.45, 0.05])
    living = rng.choice(["With family", "Hostel", "PG or rented room"], size=n_samples, p=[0.52, 0.28, 0.20])
    travel = rng.choice(["Under 30 min", "30–60 min", "1–2 hours", "Over 2 hours"], size=n_samples, p=[0.38, 0.35, 0.19, 0.08])
    attendance = rng.choice(["Below 60%", "60–75%", "75–90%", "Above 90%", "Not sure"], size=n_samples, p=[0.10, 0.25, 0.42, 0.18, 0.05])
    study = rng.choice(["Under 1", "1–2", "2–4", "Over 4"], size=n_samples, p=[0.15, 0.38, 0.34, 0.13])
    sleep = rng.choice(["Under 5", "5–6", "6–8", "Over 8 hours"], size=n_samples, p=[0.09, 0.28, 0.53, 0.10])
    mobile = rng.choice(["Under 2", "2–4", "4–6", "Over 6 hours"], size=n_samples, p=[0.22, 0.42, 0.24, 0.12])
    part_time = rng.choice(["Yes", "No"], size=n_samples, p=[0.16, 0.84])
    coaching = rng.choice(["Yes", "No"], size=n_samples, p=[0.32, 0.68])
    internet = rng.choice(["Yes", "Sometimes", "No"], size=n_samples, p=[0.68, 0.24, 0.08])
    family_support = rng.integers(1, 6, size=n_samples)
    revision = rng.integers(1, 6, size=n_samples)
    motivation = rng.integers(1, 6, size=n_samples)
    scholarship = rng.choice(["Yes", "No", "Prefer not to say"], size=n_samples, p=[0.25, 0.65, 0.10])

    # Construct realistic academic percentage correlated with habits + noise
    study_num = np.array([STUDY_HOURS_MAP[s] for s in study])
    att_num = np.array([ATTENDANCE_MAP.get(a) or 72.0 for a in attendance])
    sleep_num = np.array([SLEEP_HOURS_MAP[s] for s in sleep])
    mobile_num = np.array([MOBILE_USAGE_MAP[m] for m in mobile])
    travel_num = np.array([TRAVEL_TIME_MAP[t] for t in travel])
    inet_num = np.array([INTERNET_MAP[i] for i in internet])
    coach_num = np.array([1.0 if c == "Yes" else 0.0 for c in coaching])
    job_num = np.array([1.0 if p == "Yes" else 0.0 for p in part_time])

    sleep_bonus = np.where((sleep_num >= 6.0) & (sleep_num <= 8.0), 3.0, -1.5)
    base_score = (
        34.0
        + 3.6 * study_num
        + 0.24 * att_num
        + 2.1 * revision
        + 1.6 * motivation
        + 1.1 * family_support
        + 1.8 * inet_num
        + 1.5 * coach_num
        + sleep_bonus
        - 1.6 * mobile_num
        - 1.3 * travel_num
        - 2.2 * job_num
        + rng.normal(0, 4.8, size=n_samples)
    )
    percentages = np.clip(np.round(base_score, 1), 28.0, 96.5)

    df = pd.DataFrame(
        {
            "course": courses,
            "year_of_study": years,
            "gender": genders,
            "living_arrangement": living,
            "travel_time": travel,
            "attendance": attendance,
            "study_hours": study,
            "sleep_hours": sleep,
            "mobile_usage": mobile,
            "part_time_job": part_time,
            "coaching_tuition": coaching,
            "reliable_internet": internet,
            "family_support": family_support,
            "revision_frequency": revision,
            "motivation": motivation,
            "scholarship": scholarship,
            "percentage": percentages,
        }
    )
    return df[SURVEY_COLUMNS]
