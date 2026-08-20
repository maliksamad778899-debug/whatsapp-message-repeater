"""Tests for automation configuration and selectors."""

from automation.whatsapp import SELECTORS
from automation.browser import BrowserManager
import tempfile
from pathlib import Path


def test_selectors_structure():
    required_keys = [
        "CHAT_LIST",
        "QR_CODE",
        "MESSAGE_INPUT",
        "SEND_BUTTON",
        "INVALID_PHONE_POPUP",
        "SECURITY_CHALLENGE",
    ]
    for key in required_keys:
        assert key in SELECTORS
        assert isinstance(SELECTORS[key], list)
        assert len(SELECTORS[key]) > 0


def test_browser_manager_init():
    with tempfile.TemporaryDirectory() as tmpdir:
        profile_path = Path(tmpdir) / "profile"
        bm = BrowserManager(profile_dir=profile_path)
        assert bm.profile_dir.exists()
        assert bm.is_active is False
