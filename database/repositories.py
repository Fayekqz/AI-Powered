"""Parameterized data access repositories for Student Success Intelligence System."""

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import uuid

import pandas as pd

from database.db import db_session, hash_password, verify_password


def hash_student_code(access_code: str) -> str:
    """Create a deterministic SHA-256 hash of an anonymous student access code."""
    normalized = access_code.strip().upper()
    return hashlib.sha256(f"ssis-progress::{normalized}".encode("utf-8")).hexdigest()


class SurveyRepository:
    """Repository for anonymous student survey responses."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path

    def insert_response(
        self,
        record: Dict[str, Any],
        data_source: str = "survey",
        batch_id: Optional[str] = None,
    ) -> str:
        """Insert a single validated survey response and return its anonymous_id."""
        anon_id = record.get("anonymous_id") or f"ANON-{uuid.uuid4().hex[:10].upper()}"
        with db_session(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO survey_responses (
                    anonymous_id, data_source, batch_id,
                    course, year_of_study, gender, living_arrangement,
                    travel_time, attendance, study_hours, sleep_hours,
                    mobile_usage, part_time_job, coaching_tuition,
                    reliable_internet, family_support, revision_frequency,
                    motivation, scholarship, percentage
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    anon_id,
                    data_source,
                    batch_id,
                    record["course"],
                    record["year_of_study"],
                    record.get("gender") or "Prefer not to say",
                    record["living_arrangement"],
                    record["travel_time"],
                    record.get("attendance"),
                    record["study_hours"],
                    record["sleep_hours"],
                    record["mobile_usage"],
                    record["part_time_job"],
                    record["coaching_tuition"],
                    record["reliable_internet"],
                    int(record["family_support"]),
                    int(record["revision_frequency"]),
                    int(record["motivation"]),
                    record.get("scholarship") or "Prefer not to say",
                    float(record["percentage"]),
                ),
            )
        return anon_id

    def bulk_insert(
        self,
        df: pd.DataFrame,
        data_source: str,
        batch_id: Optional[str] = None,
    ) -> int:
        """Insert multiple cleaned records into survey_responses."""
        if df.empty:
            return 0
        batch = batch_id or f"BATCH-{uuid.uuid4().hex[:8].upper()}"
        rows = []
        for _, row in df.iterrows():
            anon_id = f"ANON-{uuid.uuid4().hex[:10].upper()}"
            attendance_val = None if pd.isna(row.get("attendance")) else str(row.get("attendance"))
            rows.append(
                (
                    anon_id,
                    data_source,
                    batch,
                    str(row["course"]),
                    str(row["year_of_study"]),
                    str(row.get("gender") or "Prefer not to say"),
                    str(row["living_arrangement"]),
                    str(row["travel_time"]),
                    attendance_val,
                    str(row["study_hours"]),
                    str(row["sleep_hours"]),
                    str(row["mobile_usage"]),
                    str(row["part_time_job"]),
                    str(row["coaching_tuition"]),
                    str(row["reliable_internet"]),
                    int(row["family_support"]),
                    int(row["revision_frequency"]),
                    int(row["motivation"]),
                    str(row.get("scholarship") or "Prefer not to say"),
                    float(row["percentage"]),
                )
            )

        with db_session(self.db_path) as conn:
            conn.executemany(
                """
                INSERT INTO survey_responses (
                    anonymous_id, data_source, batch_id,
                    course, year_of_study, gender, living_arrangement,
                    travel_time, attendance, study_hours, sleep_hours,
                    mobile_usage, part_time_job, coaching_tuition,
                    reliable_internet, family_support, revision_frequency,
                    motivation, scholarship, percentage
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
        return len(rows)

    def fetch_dataframe(self, include_synthetic: bool = True) -> pd.DataFrame:
        """Fetch survey responses as a DataFrame, optionally excluding synthetic demo data."""
        query = "SELECT * FROM survey_responses"
        params: tuple = ()
        if not include_synthetic:
            query += " WHERE data_source != ?"
            params = ("synthetic_demo",)
        query += " ORDER BY id ASC"
        with db_session(self.db_path) as conn:
            rows = conn.execute(query, params).fetchall()
        if not rows:
            return pd.DataFrame()
        return pd.DataFrame([dict(r) for r in rows])

    def get_source_counts(self) -> Dict[str, int]:
        """Return record counts grouped by data_source."""
        with db_session(self.db_path) as conn:
            rows = conn.execute(
                "SELECT data_source, COUNT(*) AS cnt FROM survey_responses GROUP BY data_source"
            ).fetchall()
        return {r["data_source"]: int(r["cnt"]) for r in rows}

    def delete_by_source(self, data_source: str) -> int:
        """Delete records belonging to a specific data_source (e.g., clearing synthetic_demo)."""
        with db_session(self.db_path) as conn:
            cur = conn.execute(
                "DELETE FROM survey_responses WHERE data_source = ?",
                (data_source,),
            )
            return cur.rowcount


class ProgressRepository:
    """Repository for consent-based, anonymous semester progress tracking."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path

    def save_snapshot(
        self,
        access_code: str,
        semester: str,
        percentage: float,
        study_hours: str,
        attendance: str,
        revision_frequency: int,
        consent_given: bool,
    ) -> int:
        """Save an academic snapshot only when explicit consent is granted."""
        if not consent_given:
            raise ValueError("Explicit student consent is required before saving progress.")
        if not access_code or len(access_code.strip()) < 4:
            raise ValueError("Access code must be at least 4 characters.")

        code_hash = hash_student_code(access_code)
        with db_session(self.db_path) as conn:
            cur = conn.execute(
                """
                INSERT INTO student_progress (
                    student_code_hash, semester, percentage,
                    study_hours, attendance, revision_frequency, consent_given
                ) VALUES (?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    code_hash,
                    semester.strip(),
                    float(percentage),
                    study_hours,
                    attendance,
                    int(revision_frequency),
                ),
            )
            return int(cur.lastrowid)

    def get_history(self, access_code: str) -> pd.DataFrame:
        """Retrieve semester history for a specific anonymous access code."""
        code_hash = hash_student_code(access_code)
        with db_session(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT id, semester, percentage, study_hours, attendance, revision_frequency, created_at
                FROM student_progress
                WHERE student_code_hash = ?
                ORDER BY id ASC
                """,
                (code_hash,),
            ).fetchall()
        if not rows:
            return pd.DataFrame()
        return pd.DataFrame([dict(r) for r in rows])

    def delete_history(self, access_code: str) -> int:
        """Allow a student to erase their saved progress records."""
        code_hash = hash_student_code(access_code)
        with db_session(self.db_path) as conn:
            cur = conn.execute(
                "DELETE FROM student_progress WHERE student_code_hash = ?",
                (code_hash,),
            )
            return cur.rowcount


class UserRepository:
    """Repository for researcher authentication."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path

    def authenticate(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Validate researcher credentials and return user info if valid."""
        with db_session(self.db_path) as conn:
            row = conn.execute(
                "SELECT id, username, password_hash, role FROM researcher_users WHERE username = ?",
                (username.strip(),),
            ).fetchone()
        if row and verify_password(password, row["password_hash"]):
            return {"id": row["id"], "username": row["username"], "role": row["role"]}
        return None

    def create_user(self, username: str, password: str, role: str = "researcher") -> int:
        """Create a new researcher user with hashed password."""
        with db_session(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO researcher_users (username, password_hash, role) VALUES (?, ?, ?)",
                (username.strip(), hash_password(password), role),
            )
            return int(cur.lastrowid)


class ModelMetadataRepository:
    """Repository for storing ML model evaluation runs and selection metadata."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path

    def save_training_run(
        self,
        results: List[Dict[str, Any]],
        data_source_summary: str,
        feature_names: List[str],
    ) -> None:
        """Persist evaluation metrics for a training run."""
        with db_session(self.db_path) as conn:
            conn.execute("UPDATE model_metadata SET is_selected = 0")
            for res in results:
                conn.execute(
                    """
                    INSERT INTO model_metadata (
                        model_name, is_selected, mae, rmse, r2_score,
                        train_size, test_size, data_source_summary,
                        feature_names_json, model_path
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        res["model_name"],
                        1 if res.get("is_selected") else 0,
                        float(res["mae"]),
                        float(res["rmse"]),
                        float(res["r2_score"]),
                        int(res["train_size"]),
                        int(res["test_size"]),
                        data_source_summary,
                        json.dumps(feature_names),
                        res["model_path"],
                    ),
                )

    def get_latest_run(self) -> List[Dict[str, Any]]:
        """Return metadata for the most recent model training run (up to 3 models)."""
        with db_session(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT * FROM model_metadata
                WHERE trained_at = (SELECT MAX(trained_at) FROM model_metadata)
                ORDER BY mae ASC
                """
            ).fetchall()
        return [dict(r) for r in rows]

    def get_selected_model(self) -> Optional[Dict[str, Any]]:
        """Return metadata for the currently active/selected model."""
        with db_session(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM model_metadata WHERE is_selected = 1 ORDER BY id DESC LIMIT 1"
            ).fetchone()
        return dict(row) if row else None
