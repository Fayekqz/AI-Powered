"""Tests for ReportLab multi-page PDF report generation."""

from modules.recommendations import generate_recommendations
from modules.report_generator import generate_student_pdf_report
from modules.study_planner import build_weekly_study_plan


def test_pdf_generation_with_missing_optional_values():
    student = {
        "course": "MCA",
        "year_of_study": "2nd",
        "gender": None,
        "living_arrangement": "Hostel",
        "travel_time": "Under 30 min",
        "attendance": "Not sure",
        "study_hours": "2–4",
        "sleep_hours": "6–8",
        "mobile_usage": "2–4",
        "part_time_job": "No",
        "coaching_tuition": "No",
        "reliable_internet": "Yes",
        "family_support": 4,
        "revision_frequency": 4,
        "motivation": 4,
        "scholarship": None,
    }
    recs = generate_recommendations(student)
    plan = build_weekly_study_plan(student)

    pdf_bytes = generate_student_pdf_report(
        student_input=student,
        estimated_percentage=76.4,
        performance_category="High Performance Potential",
        influencing_factors=[{"Feature": "Self-Study Hours", "Importance": 3.2, "Direction": "Positive association"}],
        recommendations=recs,
        weekly_plan=plan,
        model_info={"model_name": "Random Forest Regressor", "mae": 4.2, "r2_score": 0.72, "data_source_summary": "test"},
    )
    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes[:4] == b"%PDF"
    assert len(pdf_bytes) > 1500
