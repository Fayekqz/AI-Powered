"""Tests for ML training, 3-model comparison, Joblib persistence, and edge cases."""

from database.db import init_db
from modules.data_processing import generate_synthetic_demo_dataset
from modules.modeling import train_and_evaluate_models


def test_insufficient_records_disables_training(tmp_path):
    db_file = tmp_path / "ml_small.db"
    init_db(db_file)
    tiny_df = generate_synthetic_demo_dataset(n_samples=10, seed=42)

    res = train_and_evaluate_models(
        tiny_df,
        data_source_summary="test_tiny",
        model_dir=tmp_path / "models",
        db_path=db_file,
    )
    assert res["success"] is False
    assert "At least 20" in res["error"]


def test_three_model_training_and_selection(tmp_path):
    db_file = tmp_path / "ml_full.db"
    init_db(db_file)
    df = generate_synthetic_demo_dataset(n_samples=80, seed=42)
    model_dir = tmp_path / "models"

    res = train_and_evaluate_models(
        df,
        data_source_summary="synthetic_demo (80)",
        model_dir=model_dir,
        db_path=db_file,
    )
    assert res["success"] is True
    assert len(res["results"]) == 3
    assert res["train_size"] == 64
    assert res["test_size"] == 16
    assert (model_dir / "best_model.joblib").exists()

    # Best model must have lowest MAE
    maes = [r["mae"] for r in res["results"]]
    selected = [r for r in res["results"] if r["is_selected"]]
    assert len(selected) == 1
    assert selected[0]["mae"] == min(maes)
