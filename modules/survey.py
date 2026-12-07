"""Module 1: Anonymous 17-Question Student Survey validation and submission."""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from config.settings import SURVEY_QUESTIONS
from database.repositories import SurveyRepository

FORBIDDEN_PII_FIELDS = {"name", "full_name", "email", "phone", "mobile_number", "roll_number", "roll_no"}


def validate_survey_response(response: Dict[str, Any]) -> Tuple[bool, List[str], Dict[str, Any]]:
    """
    Validate a single 17-question anonymous survey submission.

    Returns:
        (is_valid, errors, cleaned_record)
    """
    errors: List[str] = []
    cleaned: Dict[str, Any] = {}

    for key in response.keys():
        if str(key).strip().lower() in FORBIDDEN_PII_FIELDS:
            errors.append(f"Personal identifier '{key}' is not permitted in anonymous surveys.")

    for q in SURVEY_QUESTIONS:
        qid = q["id"]
        label = f"Q{q['number']} ({q['label']})"
        raw_val = response.get(qid)

        if raw_val is None or (isinstance(raw_val, str) and raw_val.strip() == ""):
            if q["required"]:
                errors.append(f"{label} is required.")
            else:
                cleaned[qid] = "Prefer not to say"
            continue

        if q["type"] == "select":
            val_str = str(raw_val).strip()
            if val_str not in q["options"]:
                errors.append(f"{label} has invalid option '{val_str}'.")
            else:
                cleaned[qid] = val_str
        elif q["type"] == "likert":
            try:
                val_int = int(raw_val)
                if val_int not in q["options"]:
                    errors.append(f"{label} must be between 1 and 5.")
                else:
                    cleaned[qid] = val_int
            except (TypeError, ValueError):
                errors.append(f"{label} must be an integer between 1 and 5.")
        elif q["type"] == "number":
            try:
                val_num = float(raw_val)
                if not (q["min"] <= val_num <= q["max"]):
                    errors.append(f"{label} must be between {q['min']} and {q['max']}.")
                else:
                    cleaned[qid] = round(val_num, 2)
            except (TypeError, ValueError):
                errors.append(f"{label} must be a valid number between 0 and 100.")

    return (len(errors) == 0, errors, cleaned)


def submit_survey_response(
    response: Dict[str, Any],
    db_path: Optional[Path] = None,
) -> Tuple[bool, List[str], Optional[str]]:
    """Validate and persist an anonymous survey response."""
    is_valid, errors, cleaned = validate_survey_response(response)
    if not is_valid:
        return False, errors, None

    repo = SurveyRepository(db_path=db_path)
    anon_id = repo.insert_response(cleaned, data_source="survey")
    return True, [], anon_id
