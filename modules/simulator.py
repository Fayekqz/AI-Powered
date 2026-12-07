"""Module 6: Interactive What-If Simulator using the trained ML model."""

from pathlib import Path
from typing import Any, Dict, List, Optional

from modules.prediction import predict_student_percentage

SIMULATABLE_FIELDS = [
    ("study_hours", "Self-study hours/day"),
    ("attendance", "Average attendance"),
    ("sleep_hours", "Average sleep/night"),
    ("mobile_usage", "Mobile / social media time/day"),
    ("revision_frequency", "Revision regularity (1-5)"),
    ("motivation", "Motivation to study (1-5)"),
    ("family_support", "Family support (1-5)"),
]


def run_what_if_simulation(
    baseline_input: Dict[str, Any],
    modified_habits: Dict[str, Any],
    model_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Compare Current Scenario vs Modified Scenario using the exact same trained ML model.
    """
    base_res = predict_student_percentage(baseline_input, model_dir=model_dir)
    if not base_res.get("success"):
        return base_res

    modified_input = dict(baseline_input)
    modified_input.update(modified_habits)

    mod_res = predict_student_percentage(modified_input, model_dir=model_dir)
    if not mod_res.get("success"):
        return mod_res

    orig_pct = base_res["estimated_percentage"]
    new_pct = mod_res["estimated_percentage"]
    delta = round(new_pct - orig_pct, 2)

    changes: List[Dict[str, Any]] = []
    for key, label in SIMULATABLE_FIELDS:
        old_val = baseline_input.get(key)
        new_val = modified_input.get(key)
        if str(old_val) != str(new_val):
            changes.append(
                {
                    "Habit": label,
                    "Current": str(old_val),
                    "Modified": str(new_val),
                }
            )

    return {
        "success": True,
        "model_name": base_res["model_name"],
        "original_percentage": orig_pct,
        "modified_percentage": new_pct,
        "difference": delta,
        "changes": changes,
        "disclaimer": (
            "Simulated differences reflect patterns learned by the ML model from survey data. "
            "They are estimates only and are not guaranteed outcomes in real life."
        ),
    }
