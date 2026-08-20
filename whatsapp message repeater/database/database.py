"""SQLite database manager for persisting user settings and run history."""

from __future__ import annotations

import contextlib
import datetime
import json
import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional


def get_default_data_dir() -> Path:
    """Returns the platform-specific data directory for WhatsApp Message Repeater."""
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        data_dir = Path(local_app_data) / "WhatsAppRepeater"
    else:
        data_dir = Path.home() / ".whatsapp_repeater"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


class DatabaseManager:
    """Manages SQLite storage for settings and execution history."""

    def __init__(self, db_path: Optional[Path | str] = None) -> None:
        if db_path is None:
            self.db_path = get_default_data_dir() / "repeater.db"
        else:
            self.db_path = Path(db_path)
            self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self._init_db()

    @contextlib.contextmanager
    def _get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        """Yields a connection to the SQLite database and ensures it is closed afterwards."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def _init_db(self) -> None:
        """Creates tables if they do not exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    phone_number TEXT NOT NULL,
                    repeat_count INTEGER NOT NULL,
                    delay REAL NOT NULL,
                    status TEXT NOT NULL,
                    message_preview TEXT
                )
                """
            )
            conn.commit()

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Retrieves a setting by key."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
            row = cursor.fetchone()
            if row is None:
                return default
            try:
                return json.loads(row["value"])
            except (json.JSONDecodeError, TypeError):
                return row["value"]

    def set_setting(self, key: str, value: Any) -> None:
        """Saves or updates a setting by key."""
        serialized = json.dumps(value)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO settings (key, value)
                VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, serialized),
            )
            conn.commit()

    def save_history_entry(
        self,
        phone_number: str,
        repeat_count: int,
        delay: float,
        status: str,
        message_preview: str = "",
    ) -> None:
        """Saves a run execution record to history."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Mask middle digits for privacy if needed, but preview first few characters
        preview = message_preview[:50] + ("..." if len(message_preview) > 50 else "")
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO history (timestamp, phone_number, repeat_count, delay, status, message_preview)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (timestamp, phone_number, repeat_count, delay, status, preview),
            )
            conn.commit()

    def get_recent_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Retrieves recent execution history records."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, timestamp, phone_number, repeat_count, delay, status, message_preview
                FROM history
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]


_global_db_instance: Optional[DatabaseManager] = None


def get_db_instance() -> DatabaseManager:
    """Returns the singleton DatabaseManager instance."""
    global _global_db_instance
    if _global_db_instance is None:
        _global_db_instance = DatabaseManager()
    return _global_db_instance
