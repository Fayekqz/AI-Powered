"""Module 9: Optional Consent-Based Semester Student Progress Tracking."""

from pathlib import Path
from typing import Any, Dict, Optional

from database.repositories import ProgressRepository


def save_student_progress_snapshot(
    access_code: str,
    semester: str,
    percentage: float,
    study_hours: str,
    attendance: str,
    revision_frequency: int,
    consent_given: bool,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Validate consent and save an anonymous semester snapshot."""
    if not consent_given:
        return {
            "success": False,
            "error": (
                "Explicit consent is required to save progress. You can still view "
                "your self-check results without saving."
            ),
        }
    if not access_code or len(access_code.strip()) < 4:
        return {
            "success": False,
            "error": "Please enter an anonymous access code of at least 4 characters.",
        }
    if not semester or not semester.strip():
        return {"success": False, "error": "Please specify the academic semester."}
    if not (0.0 <= float(percentage) <= 100.0):
        return {"success": False, "error": "Percentage must be between 0 and 100."}

    repo = ProgressRepository(db_path=db_path)
    row_id = repo.save_snapshot(
        access_code=access_code,
        semester=semester,
        percentage=percentage,
        study_hours=study_hours,
        attendance=attendance,
        revision_frequency=revision_frequency,
        consent_given=True,
    )
    return {"success": True, "snapshot_id": row_id}


def get_student_progress_summary(
    access_code: str,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Fetch semester history and compute progress summary for an anonymous access code."""
    if not access_code or len(access_code.strip()) < 4:
        return {"success": False, "error": "Access code must be at least 4 characters."}

    repo = ProgressRepository(db_path=db_path)
    df = repo.get_history(access_code)
    if df.empty:
        return {
            "success": True,
            "has_records": False,
            "history_df": df,
        }

    latest_pct = float(df.iloc[-1]["percentage"])
    previous_pct = float(df.iloc[-2]["percentage"]) if len(df) >= 2 else None
    delta = round(latest_pct - previous_pct, 2) if previous_pct is not None else None

    return {
        "success": True,
        "has_records": True,
        "history_df": df,
        "latest_semester": str(df.iloc[-1]["semester"]),
        "latest_percentage": latest_pct,
        "previous_percentage": previous_pct,
        "change": delta,
        "total_snapshots": len(df),
    }
