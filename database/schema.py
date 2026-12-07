"""SQLite schema definitions for Student Success Intelligence System."""

SCHEMA_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS survey_responses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        anonymous_id TEXT NOT NULL UNIQUE,
        data_source TEXT NOT NULL DEFAULT 'survey',
        batch_id TEXT,
        course TEXT NOT NULL,
        year_of_study TEXT NOT NULL,
        gender TEXT,
        living_arrangement TEXT NOT NULL,
        travel_time TEXT NOT NULL,
        attendance TEXT,
        study_hours TEXT NOT NULL,
        sleep_hours TEXT NOT NULL,
        mobile_usage TEXT NOT NULL,
        part_time_job TEXT NOT NULL,
        coaching_tuition TEXT NOT NULL,
        reliable_internet TEXT NOT NULL,
        family_support INTEGER NOT NULL,
        revision_frequency INTEGER NOT NULL,
        motivation INTEGER NOT NULL,
        scholarship TEXT,
        percentage REAL NOT NULL CHECK (percentage >= 0.0 AND percentage <= 100.0),
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_survey_source ON survey_responses(data_source);
    """,
    """
    CREATE TABLE IF NOT EXISTS student_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_code_hash TEXT NOT NULL,
        semester TEXT NOT NULL,
        percentage REAL NOT NULL CHECK (percentage >= 0.0 AND percentage <= 100.0),
        study_hours TEXT NOT NULL,
        attendance TEXT NOT NULL,
        revision_frequency INTEGER NOT NULL CHECK (revision_frequency BETWEEN 1 AND 5),
        consent_given INTEGER NOT NULL CHECK (consent_given = 1),
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_progress_code_hash ON student_progress(student_code_hash);
    """,
    """
    CREATE TABLE IF NOT EXISTS researcher_users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'researcher',
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS model_metadata (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_name TEXT NOT NULL,
        is_selected INTEGER NOT NULL DEFAULT 0,
        mae REAL NOT NULL,
        rmse REAL NOT NULL,
        r2_score REAL NOT NULL,
        train_size INTEGER NOT NULL,
        test_size INTEGER NOT NULL,
        data_source_summary TEXT NOT NULL,
        feature_names_json TEXT NOT NULL,
        model_path TEXT NOT NULL,
        trained_at TEXT NOT NULL DEFAULT (datetime('now'))
    );
    """,
]
