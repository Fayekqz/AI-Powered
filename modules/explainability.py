"""Module 7: Explainable AI (SHAP with Permutation Feature Importance fallback)."""

from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

from modules.data_processing import engineer_numeric_features
from modules.modeling import (
    ALL_MODEL_INPUT_COLUMNS,
    CATEGORICAL_FEATURES,
    FEATURE_DISPLAY_NAMES,
    NUMERIC_FEATURES,
)
from modules.prediction import load_trained_bundle


def _map_transformed_feature_to_base(transformed_name: str) -> str:
    """Map ColumnTransformer output feature names back to original survey feature names."""
    clean = transformed_name.split("__", 1)[-1]
    if clean in FEATURE_DISPLAY_NAMES:
        return FEATURE_DISPLAY_NAMES[clean]
    for cat in CATEGORICAL_FEATURES:
        if clean.startswith(f"{cat}_"):
            return FEATURE_DISPLAY_NAMES.get(cat, cat)
    return clean


def compute_global_explainability(model_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Compute global feature importance using SHAP when compatible, or Permutation
    Feature Importance as a reliable fallback.
    """
    bundle = load_trained_bundle(model_dir=model_dir)
    if bundle is None:
        return {"success": False, "error": "No trained model found. Train a model first."}

    pipeline = bundle["pipeline"]
    X_sample = bundle.get("X_test_sample")
    y_sample = bundle.get("y_test_sample")
    if X_sample is None or y_sample is None or len(X_sample) < 3:
        return {"success": False, "error": "Not enough validation samples for explainability."}

    preprocessor = pipeline.named_steps["preprocessor"]
    regressor = pipeline.named_steps["regressor"]

    method_used = "Permutation Feature Importance"
    importance_map: Dict[str, float] = {}
    signed_association: Dict[str, float] = {}

    # Try SHAP first
    try:
        import shap

        X_trans = preprocessor.transform(X_sample)
        feature_names = list(preprocessor.get_feature_names_out())

        model_name = bundle["model_name"]
        if model_name == "Linear Regression":
            explainer = shap.LinearExplainer(regressor, X_trans)
            shap_vals = explainer.shap_values(X_trans)
        else:
            explainer = shap.TreeExplainer(regressor)
            shap_vals = explainer.shap_values(X_trans)

        shap_arr = np.asarray(shap_vals)
        if shap_arr.ndim == 3:
            shap_arr = shap_arr[:, :, 0]

        mean_abs = np.mean(np.abs(shap_arr), axis=0)
        for fname, val in zip(feature_names, mean_abs):
            base = _map_transformed_feature_to_base(fname)
            importance_map[base] = importance_map.get(base, 0.0) + float(val)

        # Estimate direction of association for numeric features using correlation with SHAP values
        for idx, fname in enumerate(feature_names):
            clean = fname.split("__", 1)[-1]
            if clean in NUMERIC_FEATURES:
                col_vals = X_trans[:, idx]
                if np.std(col_vals) > 1e-9 and np.std(shap_arr[:, idx]) > 1e-9:
                    corr = float(np.corrcoef(col_vals, shap_arr[:, idx])[0, 1])
                    base = FEATURE_DISPLAY_NAMES[clean]
                    signed_association[base] = round(corr, 3)

        method_used = f"SHAP ({model_name})"
    except Exception:
        # Reliable fallback: Permutation Feature Importance on original input columns
        perm = permutation_importance(
            pipeline,
            X_sample,
            y_sample,
            n_repeats=10,
            random_state=42,
            scoring="neg_mean_absolute_error",
        )
        for col, imp in zip(ALL_MODEL_INPUT_COLUMNS, perm.importances_mean):
            base = FEATURE_DISPLAY_NAMES.get(col, col)
            importance_map[base] = float(max(0.0, imp))
        method_used = "Permutation Feature Importance"

    imp_df = (
        pd.DataFrame(
            [
                {
                    "Feature": k,
                    "Importance": round(v, 4),
                    "Direction": (
                        "Positive association"
                        if signed_association.get(k, 0) > 0.15
                        else ("Negative association" if signed_association.get(k, 0) < -0.15 else "Context / Non-linear")
                    ),
                }
                for k, v in importance_map.items()
            ]
        )
        .sort_values("Importance", ascending=False)
        .reset_index(drop=True)
    )

    return {
        "success": True,
        "method": method_used,
        "model_name": bundle["model_name"],
        "importance_df": imp_df,
        "disclaimer": (
            "Feature importance reflects how strongly each input influences the model's "
            "predictions on validation data. It does not prove real-world causation."
        ),
    }


def explain_single_prediction(
    student_input: Dict[str, Any],
    model_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Produce plain-language reasons for a single student's predicted percentage."""
    global_res = compute_global_explainability(model_dir=model_dir)
    if not global_res.get("success"):
        return global_res

    imp_df = global_res["importance_df"]
    top_features: List[Dict[str, Any]] = imp_df.head(5).to_dict(orient="records")

    # Also highlight notable student-specific habit signals
    eng = engineer_numeric_features(pd.DataFrame([student_input])).iloc[0]
    observations: List[str] = []
    if pd.notna(eng["study_hours_num"]):
        if eng["study_hours_num"] >= 3.0:
            observations.append("Self-study hours (2+ hrs/day) are in a higher range in the model.")
        elif eng["study_hours_num"] <= 0.5:
            observations.append("Self-study hours (under 1 hr/day) lower the model's estimate.")
    if pd.notna(eng["attendance_num"]):
        if eng["attendance_num"] >= 75.0:
            observations.append("Attendance (75%+) is positively associated with higher estimates.")
        else:
            observations.append("Attendance below 75% is associated with lower model estimates.")
    if eng["mobile_usage_num"] >= 5.0:
        observations.append("High mobile/social media time (4+ hrs/day) is negatively associated with estimates.")
    if int(student_input.get("revision_frequency", 3)) >= 4:
        observations.append("Regular revision habit contributes positively to the model estimate.")

    return {
        "success": True,
        "method": global_res["method"],
        "model_name": global_res["model_name"],
        "top_features": top_features,
        "observations": observations,
        "disclaimer": global_res["disclaimer"],
    }
