"""WhatsApp Web controller with robust multi-fallback selectors and safety handling."""

from __future__ import annotations

import time
from typing import Callable, Dict, List, Optional, Tuple

from playwright.sync_api import Error as PlaywrightError, Page, TimeoutError as PlaywrightTimeoutError

from utils.logger import logger

# Modular selector definitions for WhatsApp Web
# These can be updated easily here if WhatsApp Web changes its DOM structure.
SELECTORS: Dict[str, List[str]] = {
    "CHAT_LIST": [
        "#pane-side",
        "[data-testid='chatlist-header']",
        "[aria-label='Chat list']",
        "[data-testid='chat-list']",
        "header button[aria-label*='New chat']",
        "header button[aria-label*='Community']",
        "div[role='grid']",
    ],
    "QR_CODE": [
        "canvas[aria-label*='Scan']",
        "canvas[aria-label*='QR']",
        "div[data-ref]",
        "div[data-testid='qrcode']",
        "canvas",
    ],
    "MESSAGE_INPUT": [
        "footer div[contenteditable='true']",
        "div[contenteditable='true'][data-tab='10']",
        "div[role='textbox'][data-tab='10']",
        "div[role='textbox']",
        "footer div[data-lexical-editor='true']",
        "div[title='Type a message']",
        "div[aria-placeholder='Type a message']",
        "footer [contenteditable='true'] p",
        "footer [contenteditable='true']",
    ],
    "SEND_BUTTON": [
        "button[aria-label='Send']",
        "span[data-icon='send']",
        "[data-testid='send']",
        "[data-testid='compose-btn-send']",
        "button[data-tab='11']",
    ],
    "INVALID_PHONE_POPUP": [
        "div[data-animate-modal-popup='true']",
        "div[role='dialog']",
        "div:has-text('Phone number shared via url is invalid')",
        "div:has-text('Phone number is invalid')",
        "div:has-text('URL is invalid')",
    ],
    "SECURITY_CHALLENGE": [
        "iframe[src*='captcha']",
        "div:has-text('Security check')",
        "div:has-text('Confirm your phone number')",
        "div:has-text('Verify your account')",
        "div:has-text('Two-step verification')",
    ],
    "MAIN_CHAT_CONTAINER": [
        "#main",
        "[data-testid='conversation-panel-wrapper']",
        "[data-testid='conversation-panel-body']",
        "footer",
    ],
}


class WhatsAppController:
    """Automates interactions with WhatsApp Web using Playwright."""

    WHATSAPP_URL = "https://web.whatsapp.com"

    def open_whatsapp(self, page: Page) -> None:
        """Navigates to WhatsApp Web if not already loaded."""
        current_url = page.url
        if not current_url or not current_url.startswith("https://web.whatsapp.com"):
            logger.info(f"Navigating to {self.WHATSAPP_URL}")
            page.goto(self.WHATSAPP_URL, wait_until="domcontentloaded", timeout=60000)

    def check_login_state(self, page: Page) -> str:
        """
        Detects the current state of WhatsApp Web.

        Returns one of:
            - 'logged_in': User is authenticated and chat list is present.
            - 'qr_needed': QR code is displayed waiting for mobile device scan.
            - 'security_challenge': WhatsApp presented a verification/CAPTCHA challenge.
            - 'loading': Initial loading screen or spinner.
        """
        # Check security challenge first
        for sel in SELECTORS["SECURITY_CHALLENGE"]:
            try:
                el = page.query_selector(sel)
                if el and el.is_visible():
                    return "security_challenge"
            except Exception:
                pass

        # Check if chat list is visible (Logged in)
        for sel in SELECTORS["CHAT_LIST"]:
            try:
                el = page.query_selector(sel)
                if el and el.is_visible():
                    return "logged_in"
            except Exception:
                pass

        # Check if QR code is visible
        for sel in SELECTORS["QR_CODE"]:
            try:
                el = page.query_selector(sel)
                if el and el.is_visible():
                    return "qr_needed"
            except Exception:
                pass

        return "loading"

    def wait_for_login(
        self,
        page: Page,
        timeout_sec: int = 180,
        cancel_check: Optional[Callable[[], bool]] = None,
        log_callback: Optional[Callable[[str, str], None]] = None,
    ) -> bool:
        """
        Waits until the user is authenticated on WhatsApp Web.

        Args:
            page: Playwright Page.
            timeout_sec: Maximum time in seconds to wait for login.
            cancel_check: Callable returning True if cancellation was requested.
            log_callback: Callback function(msg, level) for logging.

        Returns:
            True if logged in successfully, False if cancelled, timed out, or error.
        """
        start_time = time.time()
        last_state = ""
        logged_qr_notice = False

        while time.time() - start_time < timeout_sec:
            if cancel_check and cancel_check():
                return False

            state = self.check_login_state(page)

            if state == "logged_in":
                if log_callback:
                    log_callback("WhatsApp Web is logged in and ready.", "info")
                return True

            if state == "security_challenge":
                if log_callback:
                    log_callback(
                        "WhatsApp security challenge detected. Please complete it manually in the browser.",
                        "warning",
                    )
                time.sleep(1.0)
                continue

            if state == "qr_needed":
                if not logged_qr_notice:
                    if log_callback:
                        log_callback(
                            "QR code detected. Please scan it with your WhatsApp mobile app to link device.",
                            "info",
                        )
                    logged_qr_notice = True

            last_state = state
            time.sleep(1.0)

        if log_callback:
            log_callback("Timed out waiting for WhatsApp Web login.", "error")
        return False

    def open_chat_for_phone(
        self,
        page: Page,
        phone_number: str,
        timeout_sec: int = 45,
        cancel_check: Optional[Callable[[], bool]] = None,
        log_callback: Optional[Callable[[str, str], None]] = None,
    ) -> Tuple[bool, str]:
        """
        Navigates directly to the chat for the given phone number using WhatsApp Web URL.

        Args:
            page: Playwright Page.
            phone_number: Clean digits-only phone number with country code.
            timeout_sec: Maximum seconds to wait for the chat to open.
            cancel_check: Callable returning True if cancellation was requested.
            log_callback: Callback function(msg, level) for logging.

        Returns:
            Tuple of (success: bool, error_message: str)
        """
        target_url = f"https://web.whatsapp.com/send?phone={phone_number}"
        if log_callback:
            log_callback(f"Opening chat for +{phone_number}...", "info")

        try:
            page.goto(target_url, wait_until="domcontentloaded", timeout=45000)
        except Exception as e:
            msg = f"Failed to navigate to chat URL: {e}"
            logger.error(msg)
            return False, msg

        start_time = time.time()
        while time.time() - start_time < timeout_sec:
            if cancel_check and cancel_check():
                return False, "Operation cancelled by user."

            # 1. Check for invalid phone popup
            for sel in SELECTORS["INVALID_PHONE_POPUP"]:
                try:
                    el = page.query_selector(sel)
                    if el and el.is_visible():
                        error_text = el.inner_text().strip()
                        if "invalid" in error_text.lower() or "url" in error_text.lower():
                            return (
                                False,
                                f"WhatsApp reports this number (+{phone_number}) is not registered or is invalid.",
                            )
                except Exception:
                    pass

            # 2. Check for security challenge
            for sel in SELECTORS["SECURITY_CHALLENGE"]:
                try:
                    el = page.query_selector(sel)
                    if el and el.is_visible():
                        return (
                            False,
                            "WhatsApp security challenge presented. Please complete it manually.",
                        )
                except Exception:
                    pass

            # 3. Check for message input element
            for sel in SELECTORS["MESSAGE_INPUT"]:
                try:
                    input_el = page.query_selector(sel)
                    if input_el and input_el.is_visible() and input_el.is_editable():
                        return True, ""
                except Exception:
                    pass

            time.sleep(0.5)

        return (
            False,
            f"Timed out waiting for chat (+{phone_number}) to load. Please verify phone number and internet connection.",
        )

    def find_message_input(self, page: Page):
        """Finds the first visible and editable message input field."""
        for sel in SELECTORS["MESSAGE_INPUT"]:
            try:
                el = page.query_selector(sel)
                if el and el.is_visible() and el.is_editable():
                    return el
            except Exception:
                pass
        return None

    def send_message(
        self,
        page: Page,
        message: str,
        cancel_check: Optional[Callable[[], bool]] = None,
        log_callback: Optional[Callable[[str, str], None]] = None,
    ) -> Tuple[bool, str]:
        """
        Enters and sends the specified message in the currently open chat.

        Args:
            page: Playwright Page.
            message: Text message to send.
            cancel_check: Callable returning True if cancellation was requested.
            log_callback: Callback function(msg, level) for logging.

        Returns:
            Tuple of (success: bool, error_message: str)
        """
        if cancel_check and cancel_check():
            return False, "Operation cancelled by user."

        input_box = self.find_message_input(page)
        if not input_box:
            return False, "Message input box not found. The chat may not have finished loading."

        try:
            # Focus the input element
            input_box.click(timeout=5000)
            time.sleep(0.1)

            # Split message into lines for multi-line support
            lines = message.split("\n")
            for idx, line in enumerate(lines):
                if cancel_check and cancel_check():
                    return False, "Operation cancelled by user."

                if line:
                    # Insert line text cleanly
                    page.keyboard.insert_text(line)

                # If there are subsequent lines, insert newline using Shift+Enter
                if idx < len(lines) - 1:
                    page.keyboard.down("Shift")
                    page.keyboard.press("Enter")
                    page.keyboard.up("Shift")
                    time.sleep(0.05)

            time.sleep(0.15)

            # Send via Enter key
            page.keyboard.press("Enter")

            # Fallback check: If Enter didn't clear input, try clicking Send button if visible
            time.sleep(0.3)
            for send_sel in SELECTORS["SEND_BUTTON"]:
                try:
                    btn = page.query_selector(send_sel)
                    if btn and btn.is_visible():
                        btn.click(timeout=1000)
                        break
                except Exception:
                    pass

            return True, ""

        except PlaywrightTimeoutError:
            return False, "Timeout while interacting with message input."
        except PlaywrightError as pe:
            return False, f"Playwright automation error: {pe}"
        except Exception as e:
            return False, f"Failed to send message: {e}"
