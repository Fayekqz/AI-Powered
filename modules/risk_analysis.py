"""Module 5: Performance Risk & Support Analysis (Supportive, Group-Level)."""

from typing import Any, Dict, Tuple

import pandas as pd

from config.settings import (
    DEFAULT_HIGH_THRESHOLD,
    DEFAULT_MODERATE_THRESHOLD,
    MIN_SUBGROUP_SIZE,
)
from modules.data_processing import engineer_numeric_features

CATEGORY_ORDER = [
    "High Performance Potential",
    "Moderate Performance Potential",
    "Needs Improvement",
]


def categorize_performance(
    percentage: float,
    high_threshold: float = DEFAULT_HIGH_THRESHOLD,
    moderate_threshold: float = DEFAULT_MODERATE_THRESHOLD,
) -> str:
    """Categorize an estimated or observed percentage using supportive labels."""
    if percentage >= high_threshold:
        return "High Performance Potential"
    if percentage >= moderate_threshold:
        return "Moderate Performance Potential"
    return "Needs Improvement"


def analyze_performance_categories(
    df: pd.DataFrame,
    high_threshold: float = DEFAULT_HIGH_THRESHOLD,
    moderate_threshold: float = DEFAULT_MODERATE_THRESHOLD,
    min_subgroup_size: int = MIN_SUBGROUP_SIZE,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Compute group-level performance support distribution and associated lifestyle patterns.
    Respects minimum subgroup size before displaying sensitive subgroup breakdowns.
    """
    if df.empty:
        return pd.DataFrame(), {"total": 0, "categories": []}

    work = engineer_numeric_features(df)
    work["performance_category"] = work["percentage"].apply(
        lambda p: categorize_performance(float(p), high_threshold, moderate_threshold)
    )

    total = len(work)
    summary_rows = []
    for cat in CATEGORY_ORDER:
        sub = work[work["performance_category"] == cat]
        cnt = len(sub)
        pct_total = round((cnt / total) * 100.0, 1) if total > 0 else 0.0
        summary_rows.append(
            {
                "Category": cat,
                "Students": cnt,
                "Share (%)": pct_total,
                "Avg Percentage": round(float(sub["percentage"].mean()), 1) if cnt > 0 else None,
                "Avg Study Hours": round(float(sub["study_hours_num"].mean()), 2) if cnt > 0 else None,
                "Avg Attendance (%)": round(float(sub["attendance_num"].mean()), 1) if cnt > 0 and sub["attendance_num"].notna().any() else None,
                "Avg Revision (1-5)": round(float(sub["revision_frequency"].mean()), 2) if cnt > 0 else None,
                "Avg Mobile Hours": round(float(sub["mobile_usage_num"].mean()), 2) if cnt > 0 else None,
            }
        )

    summary_df = pd.DataFrame(summary_rows)

    # Subgroup breakdown by course (enforcing min_subgroup_size for privacy)
    course_groups = []
    for course_name, grp in work.groupby("course"):
        if len(grp) >= min_subgroup_size:
            needs_support_cnt = int((grp["performance_category"] == "Needs Improvement").sum())
            course_groups.append(
                {
                    "Course": course_name,
                    "Students": len(grp),
                    "Avg Percentage": round(float(grp["percentage"].mean()), 1),
                    "Needs Improvement (%)": round((needs_support_cnt / len(grp)) * 100.0, 1),
                }
            )

    return work, {
        "total": total,
        "summary_df": summary_df,
        "course_breakdown": pd.DataFrame(course_groups),
        "suppressed_subgroups_note": (
            f"Subgroups with fewer than {min_subgroup_size} students are suppressed "
            "to protect respondent anonymity."
        ),
    }
