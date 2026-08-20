"""Unit tests for SQLite database manager."""

import tempfile
from pathlib import Path
from database.database import DatabaseManager


def test_database_settings():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = Path(tmpdir) / "test.db"
        db = DatabaseManager(db_file)

        # Test defaults
        assert db.get_setting("non_existent", "default_val") == "default_val"

        # Set and get string
        db.set_setting("last_phone_number", "+923001234567")
        assert db.get_setting("last_phone_number") == "+923001234567"

        # Set and get int
        db.set_setting("last_repeat_count", 5)
        assert db.get_setting("last_repeat_count") == 5

        # Set and get float
        db.set_setting("last_delay", 4.5)
        assert db.get_setting("last_delay") == 4.5

        # Update existing
        db.set_setting("last_repeat_count", 10)
        assert db.get_setting("last_repeat_count") == 10


def test_database_history():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = Path(tmpdir) / "test.db"
        db = DatabaseManager(db_file)

        db.save_history_entry(
            phone_number="+923001234567",
            repeat_count=3,
            delay=2.0,
            status="Completed (3/3)",
            message_preview="Test message",
        )

        history = db.get_recent_history(10)
        assert len(history) == 1
        assert history[0]["phone_number"] == "+923001234567"
        assert history[0]["repeat_count"] == 3
        assert history[0]["status"] == "Completed (3/3)"
        assert history[0]["message_preview"] == "Test message"
