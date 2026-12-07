"""Module: AI Performance Prediction using the persisted best ML pipeline."""

from pathlib import Path
from typing import Any, Dict, Optional

import joblib
import numpy as np
import pandas as pd

from config.settings import MODEL_DIR
from modules.data_processing import engineer_numeric_features
from modules.modeling import ALL_MODEL_INPUT_COLUMNS


def load_trained_bundle(model_dir: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Load the persisted Joblib model bundle if available."""
    target_dir = Path(model_dir) if model_dir else MODEL_DIR
    model_path = target_dir / "best_model.joblib"
    if not model_path.exists():
        return None
    return joblib.load(model_path)


def predict_student_percentage(
    student_input: Dict[str, Any],
    model_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Predict estimated academic percentage for a single student's survey inputs.
    """
    bundle = load_trained_bundle(model_dir=model_dir)
    if bundle is None:
        return {
            "success": False,
            "error": (
                "No trained ML model is available yet. Please train models in the "
                "Dataset & Model Lab (or Overview) with at least 20 valid records."
            ),
        }

    row_dict = {
        "course": student_input.get("course", "MCA"),
        "year_of_study": student_input.get("year_of_study", "1st"),
        "gender": student_input.get("gender", "Prefer not to say"),
        "living_arrangement": student_input.get("living_arrangement", "With family"),
        "travel_time": student_input.get("travel_time", "30–60 min"),
        "attendance": student_input.get("attendance", "75–90%"),
        "study_hours": student_input.get("study_hours", "1–2"),
        "sleep_hours": student_input.get("sleep_hours", "6–8"),
        "mobile_usage": student_input.get("mobile_usage", "2–4"),
        "part_time_job": student_input.get("part_time_job", "No"),
        "coaching_tuition": student_input.get("coaching_tuition", "No"),
        "reliable_internet": student_input.get("reliable_internet", "Yes"),
        "family_support": int(student_input.get("family_support", 3)),
        "revision_frequency": int(student_input.get("revision_frequency", 3)),
        "motivation": int(student_input.get("motivation", 3)),
        "scholarship": student_input.get("scholarship", "Prefer not to say"),
    }

    input_df = pd.DataFrame([row_dict])
    engineered = engineer_numeric_features(input_df)
    X = engineered[ALL_MODEL_INPUT_COLUMNS]

    pipeline = bundle["pipeline"]
    raw_pred = float(pipeline.predict(X)[0])
    estimated_pct = float(np.clip(round(raw_pred, 2), 0.0, 100.0))

    selected_metrics = next(
        (r for r in bundle["all_results"] if r["model_name"] == bundle["model_name"]),
        {},
    )

    return {
        "success": True,
        "estimated_percentage": estimated_pct,
        "model_name": bundle["model_name"],
        "mae": selected_metrics.get("mae"),
        "r2_score": selected_metrics.get("r2_score"),
        "warnings": bundle.get("warnings", []),
        "data_source_summary": bundle.get("data_source_summary", "unknown"),
        "input_features": row_dict,
    }
