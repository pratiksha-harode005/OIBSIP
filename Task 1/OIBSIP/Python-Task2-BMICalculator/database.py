"""SQLite database operations for storing and retrieving BMI records."""

from contextlib import closing
from datetime import datetime
import os
import sqlite3
from typing import Dict, List, Optional


class DatabaseError(Exception):
    """Friendly exception raised when any SQLite operation fails."""


class BMIDatabase:
    """Manages SQLite persistence for multiple users' BMI records."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        if db_path is None:
            db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bmi_records.db")
        self.db_path = db_path
        self.init_db()

    def _connect(self) -> sqlite3.Connection:
        """Open a SQLite connection with Row factory enabled."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not connect to the database: {exc}") from exc

    def init_db(self) -> None:
        """Create the bmi_records table if it does not already exist."""
        try:
            with closing(self._connect()) as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS bmi_records (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_name TEXT NOT NULL,
                        weight REAL NOT NULL,
                        height REAL NOT NULL,
                        bmi REAL NOT NULL,
                        category TEXT NOT NULL,
                        recorded_at TEXT NOT NULL
                    )
                    """
                )
                conn.commit()
        except (sqlite3.Error, OSError) as exc:
            raise DatabaseError(f"Failed to initialize the database: {exc}") from exc

    def add_record(
        self,
        user_name: str,
        weight: float,
        height: float,
        bmi: float,
        category: str,
        recorded_at: Optional[str] = None,
    ) -> int:
        """Insert a new BMI record and return its row ID."""
        timestamp = recorded_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with closing(self._connect()) as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO bmi_records (user_name, weight, height, bmi, category, recorded_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (user_name.strip(), weight, height, bmi, category, timestamp),
                )
                conn.commit()
                return int(cursor.lastrowid)
        except (sqlite3.Error, OSError) as exc:
            raise DatabaseError(f"Could not save record to database: {exc}") from exc

    def get_users(self) -> List[str]:
        """Return a sorted list of distinct user names."""
        try:
            with closing(self._connect()) as conn:
                rows = conn.execute(
                    """
                    SELECT DISTINCT user_name
                    FROM bmi_records
                    ORDER BY LOWER(user_name) ASC
                    """
                ).fetchall()
                return [row["user_name"] for row in rows]
        except (sqlite3.Error, OSError) as exc:
            raise DatabaseError(f"Could not load user list: {exc}") from exc

    def get_user_records(self, user_name: str, ascending: bool = False) -> List[Dict]:
        """Fetch all BMI records for a specific user (case-insensitive)."""
        order = "ASC" if ascending else "DESC"
        try:
            with closing(self._connect()) as conn:
                rows = conn.execute(
                    f"""
                    SELECT id, user_name, weight, height, bmi, category, recorded_at
                    FROM bmi_records
                    WHERE LOWER(user_name) = LOWER(?)
                    ORDER BY recorded_at {order}, id {order}
                    """,
                    (user_name.strip(),),
                ).fetchall()
                return [dict(row) for row in rows]
        except (sqlite3.Error, OSError) as exc:
            raise DatabaseError(f"Could not load records for '{user_name}': {exc}") from exc

    def delete_record(self, record_id: int) -> None:
        """Delete a single BMI record by its ID."""
        try:
            with closing(self._connect()) as conn:
                conn.execute("DELETE FROM bmi_records WHERE id = ?", (record_id,))
                conn.commit()
        except (sqlite3.Error, OSError) as exc:
            raise DatabaseError(f"Could not delete record: {exc}") from exc
