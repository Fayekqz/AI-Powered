"""Tests for the 17-question anonymous student survey module."""

from database.db import init_db
from modules.survey import submit_survey_response, validate_survey_response


def _valid_payload():
    return {
        "course": "MCA",
        "year_of_study": "2nd",
        "gender": "Prefer not to say",
        "living_arrangement": "With family",
        "travel_time": "30–60 min",
        "attendance": "75–90%",
        "study_hours": "2–4",
        "sleep_hours": "6–8",
        "mobile_usage": "2–4",
        "part_time_job": "No",
        "coaching_tuition": "Yes",
        "reliable_internet": "Yes",
        "family_support": 4,
        "revision_frequency": 3,
        "motivation": 4,
        "scholarship": "No",
        "percentage": 76.5,
    }


def test_valid_survey_submission(tmp_path):
    db_file = tmp_path / "survey_test.db"
    init_db(db_file)
    ok, errors, anon_id = submit_survey_response(_valid_payload(), db_path=db_file)
    assert ok is True
    assert errors == []
    assert anon_id.startswith("ANON-")


def test_survey_rejects_pii_and_invalid_percentage():
    bad = _valid_payload()
    bad["email"] = "student@college.edu"
    bad["percentage"] = 105.0
    ok, errors, _ = validate_survey_response(bad)
    assert ok is False
    assert len(errors) >= 2


def test_survey_handles_optional_fields_omitted():
    payload = _valid_payload()
    del payload["gender"]
    del payload["scholarship"]
    ok, errors, cleaned = validate_survey_response(payload)
    assert ok is True
    assert cleaned["gender"] == "Prefer not to say"
    assert cleaned["scholarship"] == "Prefer not to say"
