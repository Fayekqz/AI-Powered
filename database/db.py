"""SQLite connection management and database initialization."""

from contextlib import contextmanager
import hashlib
import hmac
import os
from pathlib import Path
import sqlite3
from typing import Iterator, Optional

from config.settings import DATABASE_PATH, RESEARCHER_PASSWORD, RESEARCHER_USERNAME
from database.schema import SCHEMA_STATEMENTS


def hash_password(password: str, salt: Optional[bytes] = None) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random 16-byte salt."""
    if salt is None:
        salt = os.urandom(16)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return f"{salt.hex()}:{derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored PBKDF2-HMAC-SHA256 hash."""
    try:
        salt_hex, hash_hex = stored_hash.split(":", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
        return hmac.compare_digest(derived, expected)
    except (ValueError, TypeError):
        return False


def get_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    """Open a configured SQLite connection."""
    target = Path(db_path) if db_path else DATABASE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def db_session(db_path: Optional[Path] = None) -> Iterator[sqlite3.Connection]:
    """Transactional context manager for SQLite operations."""
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Optional[Path] = None) -> None:
    """Initialize all database tables and seed the default researcher account."""
    with db_session(db_path) as conn:
        for stmt in SCHEMA_STATEMENTS:
            conn.execute(stmt)

        existing = conn.execute(
            "SELECT id FROM researcher_users WHERE username = ?",
            (RESEARCHER_USERNAME,),
        ).fetchone()
        if existing is None:
            conn.execute(
                "INSERT INTO researcher_users (username, password_hash, role) VALUES (?, ?, ?)",
                (RESEARCHER_USERNAME, hash_password(RESEARCHER_PASSWORD), "researcher"),
            )
