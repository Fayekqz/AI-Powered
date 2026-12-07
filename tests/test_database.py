"""Database, authentication, and consent-based progress tracking tests."""

import pytest

from config.settings import RESEARCHER_PASSWORD, RESEARCHER_USERNAME
from database.db import hash_password, init_db, verify_password
from database.repositories import ProgressRepository, SurveyRepository, UserRepository
from modules.progress_tracking import get_student_progress_summary, save_student_progress_snapshot


def test_password_hashing_and_verification():
    hashed = hash_password("SecretPass123!")
    assert verify_password("SecretPass123!", hashed) is True
    assert verify_password("WrongPass", hashed) is False


def test_db_init_and_researcher_auth(tmp_path):
    db_file = tmp_path / "test.db"
    init_db(db_file)

    user_repo = UserRepository(db_file)
    auth_ok = user_repo.authenticate(RESEARCHER_USERNAME, RESEARCHER_PASSWORD)
    assert auth_ok is not None
    assert auth_ok["username"] == RESEARCHER_USERNAME

    auth_fail = user_repo.authenticate(RESEARCHER_USERNAME, "incorrect")
    assert auth_fail is None


def test_progress_tracking_requires_consent(tmp_path):
    db_file = tmp_path / "test.db"
    init_db(db_file)

    res_no_consent = save_student_progress_snapshot(
        access_code="MCA2026",
        semester="Sem 1",
        percentage=74.5,
        study_hours="2–4",
        attendance="75–90%",
        revision_frequency=4,
        consent_given=False,
        db_path=db_file,
    )
    assert res_no_consent["success"] is False

    res_ok = save_student_progress_snapshot(
        access_code="MCA2026",
        semester="Sem 1",
        percentage=74.5,
        study_hours="2–4",
        attendance="75–90%",
        revision_frequency=4,
        consent_given=True,
        db_path=db_file,
    )
    assert res_ok["success"] is True

    save_student_progress_snapshot(
        access_code="MCA2026",
        semester="Sem 2",
        percentage=81.0,
        study_hours="2–4",
        attendance="Above 90%",
        revision_frequency=5,
        consent_given=True,
        db_path=db_file,
    )

    summary = get_student_progress_summary("MCA2026", db_path=db_file)
    assert summary["success"] is True
    assert summary["has_records"] is True
    assert summary["total_snapshots"] == 2
    assert summary["change"] == 6.5

    deleted = ProgressRepository(db_file).delete_history("MCA2026")
    assert deleted == 2


def test_survey_source_separation(tmp_path):
    db_file = tmp_path / "test.db"
    init_db(db_file)
    repo = SurveyRepository(db_file)

    sample_rec = {
        "course": "MCA",
        "year_of_study": "1st",
        "gender": "Female",
        "living_arrangement": "Hostel",
        "travel_time": "Under 30 min",
        "attendance": "75–90%",
        "study_hours": "2–4",
        "sleep_hours": "6–8",
        "mobile_usage": "2–4",
        "part_time_job": "No",
        "coaching_tuition": "No",
        "reliable_internet": "Yes",
        "family_support": 4,
        "revision_frequency": 4,
        "motivation": 5,
        "scholarship": "No",
        "percentage": 78.0,
    }
    repo.insert_response(sample_rec, data_source="survey")
    repo.insert_response(sample_rec, data_source="synthetic_demo")

    all_df = repo.fetch_dataframe(include_synthetic=True)
    genuine_df = repo.fetch_dataframe(include_synthetic=False)
    assert len(all_df) == 2
    assert len(genuine_df) == 1
    assert genuine_df.iloc[0]["data_source"] == "survey"
