"""Module 4: Analytics KPIs, Filtering, Correlations, and Plain-Language Insights."""

from typing import Any, Dict, List

import pandas as pd

from config.settings import PASS_THRESHOLD_DEFAULT
from modules.data_processing import engineer_numeric_features


def apply_dashboard_filters(
    df: pd.DataFrame,
    courses: List[str],
    years: List[str],
    genders: List[str],
    living: List[str],
) -> pd.DataFrame:
    """Apply multi-select demographic/academic filters to the survey DataFrame."""
    if df.empty:
        return df

    filtered = df.copy()
    if courses:
        filtered = filtered[filtered["course"].isin(courses)]
    if years:
        filtered = filtered[filtered["year_of_study"].isin(years)]
    if genders:
        filtered = filtered[filtered["gender"].fillna("Prefer not to say").isin(genders)]
    if living:
        filtered = filtered[filtered["living_arrangement"].isin(living)]
    return filtered


def compute_kpis(
    df: pd.DataFrame,
    pass_threshold: float = PASS_THRESHOLD_DEFAULT,
    support_threshold: float = 55.0,
) -> Dict[str, Any]:
    """Compute top-level dashboard KPIs from the filtered dataset."""
    if df.empty:
        return {
            "total_responses": 0,
            "avg_percentage": 0.0,
            "pass_percentage": 0.0,
            "avg_study_hours": 0.0,
            "avg_attendance": 0.0,
            "needing_support_count": 0,
            "needing_support_pct": 0.0,
        }

    work = engineer_numeric_features(df)
    total = len(work)
    avg_pct = round(float(work["percentage"].mean()), 1)
    pass_pct = round(float((work["percentage"] >= pass_threshold).mean() * 100.0), 1)
    avg_study = round(float(work["study_hours_num"].mean()), 2)
    avg_att = (
        round(float(work["attendance_num"].mean()), 1)
        if work["attendance_num"].notna().any()
        else 0.0
    )
    support_cnt = int((work["percentage"] < support_threshold).sum())
    support_pct = round((support_cnt / total) * 100.0, 1)

    return {
        "total_responses": total,
        "avg_percentage": avg_pct,
        "pass_percentage": pass_pct,
        "avg_study_hours": avg_study,
        "avg_attendance": avg_att,
        "needing_support_count": support_cnt,
        "needing_support_pct": support_pct,
    }


def compute_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Pearson correlation matrix among numeric academic and lifestyle factors."""
    if df.empty:
        return pd.DataFrame()

    work = engineer_numeric_features(df)
    cols_map = {
        "percentage": "Percentage",
        "study_hours_num": "Study Hours",
        "attendance_num": "Attendance",
        "sleep_hours_num": "Sleep",
        "mobile_usage_num": "Mobile Time",
        "travel_time_num": "Travel Time",
        "revision_frequency": "Revision",
        "motivation": "Motivation",
        "family_support": "Family Support",
    }
    available = [c for c in cols_map if c in work.columns]
    corr = work[available].corr().rename(index=cols_map, columns=cols_map)
    return corr.round(2)


def generate_group_insight(df: pd.DataFrame, group_col: str, label: str) -> str:
    """Generate a non-causal plain-language insight comparing group averages."""
    if df.empty or group_col not in df.columns:
        return f"No records available to summarise {label}."
    grouped = df.groupby(group_col, dropna=True)["percentage"].agg(["mean", "count"])
    if grouped.empty:
        return f"Insufficient non-missing data for {label}."
    best_group = grouped["mean"].idxmax()
    best_val = round(float(grouped.loc[best_group, "mean"]), 1)
    lowest_group = grouped["mean"].idxmin()
    lowest_val = round(float(grouped.loc[lowest_group, "mean"]), 1)
    return (
        f"In this dataset, students in the '{best_group}' {label} group show a higher average "
        f"percentage ({best_val}%) compared to '{lowest_group}' ({lowest_val}%). "
        "This reflects an observed association, not proof of causation."
    )
