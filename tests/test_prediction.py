"""Tests for Prediction, What-If Simulator, Explainability, Risk Analysis & Recommendations."""

from database.db import init_db
from modules.data_processing import generate_synthetic_demo_dataset
from modules.explainability import compute_global_explainability
from modules.modeling import train_and_evaluate_models
from modules.prediction import predict_student_percentage
from modules.recommendations import generate_recommendations
from modules.risk_analysis import analyze_performance_categories
from modules.simulator import run_what_if_simulation
from modules.study_planner import build_weekly_study_plan


def _sample_student():
    return {
        "course": "MCA",
        "year_of_study": "1st",
        "gender": "Male",
        "living_arrangement": "With family",
        "travel_time": "30–60 min",
        "attendance": "60–75%",
        "study_hours": "Under 1",
        "sleep_hours": "5–6",
        "mobile_usage": "4–6",
        "part_time_job": "No",
        "coaching_tuition": "No",
        "reliable_internet": "Yes",
        "family_support": 3,
        "revision_frequency": 2,
        "motivation": 3,
        "scholarship": "No",
    }


def test_prediction_simulator_and_xai(tmp_path):
    db_file = tmp_path / "pred.db"
    model_dir = tmp_path / "models"
    init_db(db_file)
    df = generate_synthetic_demo_dataset(n_samples=100, seed=42)
    train_and_evaluate_models(df, data_source_summary="test", model_dir=model_dir, db_path=db_file)

    student = _sample_student()
    pred = predict_student_percentage(student, model_dir=model_dir)
    assert pred["success"] is True
    assert 0.0 <= pred["estimated_percentage"] <= 100.0

    sim = run_what_if_simulation(
        student,
        {"study_hours": "Over 4", "attendance": "Above 90%", "mobile_usage": "Under 2", "revision_frequency": 5},
        model_dir=model_dir,
    )
    assert sim["success"] is True
    assert len(sim["changes"]) == 4

    xai = compute_global_explainability(model_dir=model_dir)
    assert xai["success"] is True
    assert not xai["importance_df"].empty


def test_risk_analysis_and_planner():
    df = generate_synthetic_demo_dataset(n_samples=60, seed=42)
    _, analysis = analyze_performance_categories(df)
    assert analysis["total"] == 60
    assert len(analysis["summary_df"]) == 3

    student = _sample_student()
    recs = generate_recommendations(student)
    assert len(recs) >= 3

    plan = build_weekly_study_plan(student)
    assert len(plan["schedule_df"]) == 7
