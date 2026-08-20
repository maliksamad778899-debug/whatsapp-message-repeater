"""Application entry point for WhatsApp Message Repeater."""

from __future__ import annotations

import signal
import sys
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from database.database import get_db_instance
from ui.main_window import MainWindow
from utils.logger import setup_app_logger


def main() -> None:
    """Initializes and runs the WhatsApp Message Repeater application."""
    # Setup logger
    logger = setup_app_logger()
    logger.info("Starting WhatsApp Message Repeater...")

    # Enable Ctrl+C handling in Qt event loop
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    # Initialize PySide6 application
    app = QApplication(sys.argv)
    app.setApplicationName("WhatsApp Message Repeater")
    app.setOrganizationName("PersonalTools")

    # Periodic timer to allow Python signal handling (SIGINT / Ctrl+C)
    timer = QTimer()
    timer.timeout.connect(lambda: None)
    timer.start(500)

    # Initialize database
    db = get_db_instance()

    # Create and display main window
    window = MainWindow(db=db)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
