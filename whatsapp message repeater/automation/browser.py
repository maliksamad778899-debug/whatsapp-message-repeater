"""Browser lifecycle and persistent session manager using Playwright Chromium."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from playwright.sync_api import BrowserContext, Page, Playwright, sync_playwright

from database.database import get_default_data_dir
from utils.logger import logger


class BrowserManager:
    """Manages persistent Playwright Chromium browser sessions."""

    def __init__(self, profile_dir: Optional[Path | str] = None) -> None:
        if profile_dir is None:
            self.profile_dir = get_default_data_dir() / "browser_profile"
        else:
            self.profile_dir = Path(profile_dir)

        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self._playwright: Optional[Playwright] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None

    @property
    def is_active(self) -> bool:
        """Returns True if the browser context and page are active and not closed."""
        try:
            return (
                self._context is not None
                and self._page is not None
                and not self._page.is_closed()
            )
        except Exception:
            return False

    def get_or_launch_page(self, headless: bool = False) -> Page:
        """
        Launches or retrieves the active persistent Chromium page.

        Args:
            headless: Whether to run browser in headless mode. Default is False.

        Returns:
            The active Playwright Page object.
        """
        if self.is_active and self._page is not None:
            return self._page

        logger.info(f"Launching persistent browser context at: {self.profile_dir}")
        self._playwright = sync_playwright().start()

        # Browser launch args for a clean, stable session
        args = [
            "--disable-blink-features=AutomationControlled",
            "--no-default-browser-check",
            "--disable-infobars",
            "--start-maximized",
        ]

        self._context = self._playwright.chromium.launch_persistent_context(
            user_data_dir=str(self.profile_dir),
            headless=headless,
            viewport=None,  # Allows native window size with --start-maximized
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            args=args,
            ignore_default_args=["--enable-automation"],
        )

        pages = self._context.pages
        if pages:
            self._page = pages[0]
        else:
            self._page = self._context.new_page()

        # Bring window to front
        try:
            self._page.bring_to_front()
        except Exception:
            pass

        return self._page

    def close(self) -> None:
        """Safely closes the active browser context and stops Playwright."""
        logger.info("Closing browser context and releasing resources...")
        try:
            if self._page and not self._page.is_closed():
                self._page.close()
        except Exception as e:
            logger.debug(f"Error closing page: {e}")
        finally:
            self._page = None

        try:
            if self._context:
                self._context.close()
        except Exception as e:
            logger.debug(f"Error closing context: {e}")
        finally:
            self._context = None

        try:
            if self._playwright:
                self._playwright.stop()
        except Exception as e:
            logger.debug(f"Error stopping playwright: {e}")
        finally:
            self._playwright = None

        logger.info("Browser cleanup completed.")
