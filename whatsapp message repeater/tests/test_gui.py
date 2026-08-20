"""Unit tests for PySide6 GUI components and interactions."""

import os
import pytest
import tempfile
from pathlib import Path

# Run Qt offscreen for headless CI/testing
os.environ["QT_QPA_PLATFORM"] = "offscreen"

def test_main_window_initialization(qapp=None):
    from PySide6.QtWidgets import QApplication
    from ui.main_window import MainWindow
    from database.database import DatabaseManager

    app = QApplication.instance() or QApplication([])

    with tempfile.TemporaryDirectory() as tmpdir:
        db = DatabaseManager(Path(tmpdir) / "test_gui.db")
        window = MainWindow(db=db)

        # Test initial states
        assert window.windowTitle() == "WhatsApp Message Repeater"
        assert window.repeat_spin.value() >= 1
        assert window.delay_spin.value() >= 1.0
        assert window.start_btn.isEnabled() is True
        assert window.stop_btn.isEnabled() is False

        # Test character counter updates
        window.message_input.setPlainText("Hello World!")
        assert "12" in window.char_counter_label.text()

        # Test clear inputs
        window.clear_btn.click()
        assert window.message_input.toPlainText() == ""
        assert "0" in window.char_counter_label.text()

        # Test status update
        window.update_status("Sending message...", "active")
        assert window.status_badge.text() == "Sending message..."

        # Test enabling/disabling inputs
        window.set_inputs_enabled(False)
        assert window.start_btn.isEnabled() is False
        assert window.stop_btn.isEnabled() is True
        assert window.phone_input.isEnabled() is False

        window.set_inputs_enabled(True)
        assert window.start_btn.isEnabled() is True
        assert window.stop_btn.isEnabled() is False
        assert window.phone_input.isEnabled() is True
