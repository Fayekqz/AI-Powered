"""Module 3: Machine Learning Training, Evaluation, Comparison, and Persistence."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from config.settings import (
    MIN_TRAINING_RECORDS,
    MODEL_DIR,
    RANDOM_STATE,
    SMALL_DATASET_WARNING_THRESHOLD,
)
from database.repositories import ModelMetadataRepository
from modules.data_processing import engineer_numeric_features

NUMERIC_FEATURES = [
    "study_hours_num",
    "attendance_num",
    "sleep_hours_num",
    "mobile_usage_num",
    "travel_time_num",
    "internet_num",
    "part_time_job_num",
    "coaching_tuition_num",
    "year_num",
    "family_support",
    "revision_frequency",
    "motivation",
]

CATEGORICAL_FEATURES = [
    "course",
    "living_arrangement",
    "gender",
    "scholarship",
]

ALL_MODEL_INPUT_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES

FEATURE_DISPLAY_NAMES = {
    "study_hours_num": "Self-Study Hours",
    "attendance_num": "Class Attendance",
    "sleep_hours_num": "Sleep Duration",
    "mobile_usage_num": "Mobile / Social Media Time",
    "travel_time_num": "Daily Travel Time",
    "internet_num": "Reliable Internet",
    "part_time_job_num": "Part-Time Job",
    "coaching_tuition_num": "Coaching / Tuition",
    "year_num": "Year of Study",
    "family_support": "Family Support",
    "revision_frequency": "Revision Frequency",
    "motivation": "Study Motivation",
    "course": "Course",
    "living_arrangement": "Living Arrangement",
    "gender": "Gender",
    "scholarship": "Scholarship",
}


def build_preprocessor() -> ColumnTransformer:
    """Create a leak-free Scikit-learn ColumnTransformer for numeric & categorical features."""
    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )


def get_candidate_models() -> Dict[str, Any]:
    """Return the three regression models required by the synopsis."""
    return {
        "Linear Regression": LinearRegression(),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=150,
            max_depth=8,
            min_samples_leaf=2,
            random_state=RANDOM_STATE,
        ),
        "Gradient Boosting Regressor": GradientBoostingRegressor(
            n_estimators=120,
            learning_rate=0.08,
            max_depth=3,
            random_state=RANDOM_STATE,
        ),
    }


def train_and_evaluate_models(
    df: pd.DataFrame,
    data_source_summary: str = "unknown",
    model_dir: Optional[Path] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Train Linear Regression, Random Forest, and Gradient Boosting on an 80/20 split,
    select the best model by lowest validation MAE, and persist it with Joblib.
    """
    target_model_dir = Path(model_dir) if model_dir else MODEL_DIR
    target_model_dir.mkdir(parents=True, exist_ok=True)

    if df.empty or len(df) < MIN_TRAINING_RECORDS:
        return {
            "success": False,
            "error": (
                f"Insufficient valid records ({len(df)}). At least {MIN_TRAINING_RECORDS} valid "
                "records are required to train and validate models reliably."
            ),
            "results": [],
        }

    prepared = engineer_numeric_features(df)
    prepared = prepared.dropna(subset=["percentage"]).copy()
    if len(prepared) < MIN_TRAINING_RECORDS:
        return {
            "success": False,
            "error": (
                f"Only {len(prepared)} records have valid percentage targets. "
                f"At least {MIN_TRAINING_RECORDS} are required."
            ),
            "results": [],
        }

    X = prepared[ALL_MODEL_INPUT_COLUMNS]
    y = prepared["percentage"].astype(float)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=RANDOM_STATE
    )

    warnings: List[str] = []
    if len(prepared) < SMALL_DATASET_WARNING_THRESHOLD:
        warnings.append(
            f"Small dataset ({len(prepared)} records): evaluation metrics may exhibit high variance "
            "and limited generalisation to unseen student cohorts."
        )

    candidates = get_candidate_models()
    results: List[Dict[str, Any]] = []
    trained_pipelines: Dict[str, Pipeline] = {}

    for name, estimator in candidates.items():
        pipeline = Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("regressor", estimator),
            ]
        )
        pipeline.fit(X_train, y_train)
        preds = np.clip(pipeline.predict(X_test), 0.0, 100.0)

        mae = float(mean_absolute_error(y_test, preds))
        rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
        r2 = float(r2_score(y_test, preds))

        trained_pipelines[name] = pipeline
        results.append(
            {
                "model_name": name,
                "mae": round(mae, 4),
                "rmse": round(rmse, 4),
                "r2_score": round(r2, 4),
                "train_size": int(len(X_train)),
                "test_size": int(len(X_test)),
                "is_selected": False,
            }
        )

    # Select best model prioritising lowest MAE
    results.sort(key=lambda r: r["mae"])
    best_name = results[0]["model_name"]
    results[0]["is_selected"] = True

    best_model_path = target_model_dir / "best_model.joblib"
    for r in results:
        r["model_path"] = str(best_model_path)

    # Save best model bundle along with reference training sample for SHAP/permutation XAI
    bundle = {
        "model_name": best_name,
        "pipeline": trained_pipelines[best_name],
        "all_results": results,
        "feature_columns": ALL_MODEL_INPUT_COLUMNS,
        "numeric_features": NUMERIC_FEATURES,
        "categorical_features": CATEGORICAL_FEATURES,
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "data_source_summary": data_source_summary,
        "warnings": warnings,
        "X_test_sample": X_test.head(100),
        "y_test_sample": y_test.head(100),
    }
    joblib.dump(bundle, best_model_path)

    meta_json_path = target_model_dir / "model_metadata.json"
    with open(meta_json_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "selected_model": best_name,
                "results": results,
                "data_source_summary": data_source_summary,
                "warnings": warnings,
            },
            f,
            indent=2,
        )

    repo = ModelMetadataRepository(db_path=db_path)
    repo.save_training_run(results, data_source_summary, ALL_MODEL_INPUT_COLUMNS)

    return {
        "success": True,
        "selected_model": best_name,
        "results": results,
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "warnings": warnings,
        "model_path": str(best_model_path),
    }
