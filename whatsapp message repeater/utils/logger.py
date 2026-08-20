"""Logging utilities for WhatsApp Message Repeater."""

from __future__ import annotations

import datetime
import logging
import sys


def get_timestamp_str() -> str:
    """Returns the current local time in [HH:MM:SS] format."""
    return datetime.datetime.now().strftime("[%H:%M:%S]")


def format_log_entry(message: str) -> str:
    """Formats a message with the current timestamp."""
    return f"{get_timestamp_str()} {message}"


def setup_app_logger() -> logging.Logger:
    """Configures and returns the application logger."""
    logger = logging.getLogger("WhatsAppRepeater")
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


logger = setup_app_logger()
