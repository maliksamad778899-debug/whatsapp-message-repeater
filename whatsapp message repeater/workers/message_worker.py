"""QThread worker to run Playwright WhatsApp automation without blocking the GUI."""

from __future__ import annotations

import enum
import threading
import time
from typing import Optional

from PySide6.QtCore import QThread, Signal

from automation.browser import BrowserManager
from automation.whatsapp import WhatsAppController
from database.database import get_db_instance
from utils.logger import logger


class AutomationTaskType(enum.Enum):
    """Types of tasks executed by the MessageWorker."""

    OPEN_BROWSER_ONLY = "open_browser_only"
    SEND_MESSAGES = "send_messages"


class MessageWorker(QThread):
    """
    Background worker thread running Playwright automation.
    Communicates with the PySide6 UI through Qt Signals.
    """

    # Signals
    progress = Signal(int, int)  # current, total
    status_changed = Signal(str, str)  # status_text, status_type (info, active, success, stopped, error)
    log_emitted = Signal(str, str)  # message, level (info, warning, error, success)
    finished_all = Signal(int)  # total sent
    stopped = Signal(int)  # count sent before stopping
    error_occurred = Signal(str)  # error description
    browser_ready = Signal()  # browser launched and ready

    def __init__(
        self,
        task_type: AutomationTaskType,
        browser_manager: BrowserManager,
        phone_number: str = "",
        message: str = "",
        repeat_count: int = 1,
        delay_seconds: float = 3.0,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.task_type = task_type
        self.browser_manager = browser_manager
        self.phone_number = phone_number
        self.message = message
        self.repeat_count = repeat_count
        self.delay_seconds = delay_seconds

        self._stop_event = threading.Event()
        self.whatsapp_controller = WhatsAppController()

    def request_stop(self) -> None:
        """Signals the worker to abort execution immediately."""
        self._stop_event.set()

    def is_stop_requested(self) -> bool:
        """Checks whether the user requested to stop."""
        return self._stop_event.is_set()

    def _sleep_interruptible(self, duration_sec: float) -> bool:
        """
        Sleeps for duration_sec in 100ms chunks, checking if stop was requested.
        Returns True if uninterrupted, False if stop was requested.
        """
        start = time.time()
        while time.time() - start < duration_sec:
            if self.is_stop_requested():
                return False
            time.sleep(0.1)
        return True

    def _log(self, text: str, level: str = "info") -> None:
        """Helper to emit log signal and log via python logger."""
        if level == "error":
            logger.error(text)
        elif level == "warning":
            logger.warning(text)
        else:
            logger.info(text)
        self.log_emitted.emit(text, level)

    def run(self) -> None:
        """Main worker execution loop."""
        try:
            if self.task_type == AutomationTaskType.OPEN_BROWSER_ONLY:
                self._run_open_browser()
            elif self.task_type == AutomationTaskType.SEND_MESSAGES:
                self._run_send_messages()
        except Exception as e:
            logger.exception(f"Unexpected worker error: {e}")
            self.status_changed.emit("Error", "error")
            self._log(f"Fatal error: {e}", "error")
            self.error_occurred.emit(str(e))

    def _run_open_browser(self) -> None:
        """Opens WhatsApp Web in browser for user login/preview."""
        self.status_changed.emit("Opening WhatsApp...", "active")
        self._log("Opening WhatsApp Web...")

        page = self.browser_manager.get_or_launch_page(headless=False)
        if self.is_stop_requested():
            self.status_changed.emit("Stopped", "stopped")
            self._log("Cancelled browser launch.", "warning")
            self.stopped.emit(0)
            return

        self.whatsapp_controller.open_whatsapp(page)
        self.status_changed.emit("Waiting for login...", "active")
        self._log("Waiting for WhatsApp Web login / scan...")

        is_logged_in = self.whatsapp_controller.wait_for_login(
            page=page,
            timeout_sec=300,
            cancel_check=self.is_stop_requested,
            log_callback=self._log,
        )

        if self.is_stop_requested():
            self.status_changed.emit("Stopped", "stopped")
            self._log("Stopped by user.", "warning")
            self.stopped.emit(0)
            return

        if is_logged_in:
            self.status_changed.emit("WhatsApp is ready", "success")
            self._log("WhatsApp Web session is active and ready.", "success")
            self.browser_ready.emit()
        else:
            self.status_changed.emit("Login timed out", "error")
            self._log("Login timed out or was not completed.", "error")
            self.error_occurred.emit("WhatsApp Web login was not completed.")

    def _run_send_messages(self) -> None:
        """Executes message repeating workflow."""
        db = get_db_instance()
        sent_count = 0

        self.status_changed.emit("Opening WhatsApp...", "active")
        self._log("Opening WhatsApp Web...")

        try:
            page = self.browser_manager.get_or_launch_page(headless=False)
        except Exception as e:
            self.status_changed.emit("Error", "error")
            self._log(f"Failed to launch browser: {e}", "error")
            self.error_occurred.emit(f"Could not launch browser: {e}")
            db.save_history_entry(
                phone_number=self.phone_number,
                repeat_count=self.repeat_count,
                delay=self.delay_seconds,
                status="Failed (Browser Launch)",
                message_preview=self.message,
            )
            return

        if self.is_stop_requested():
            self._handle_stop(sent_count, db)
            return

        # Ensure on WhatsApp Web
        self.whatsapp_controller.open_whatsapp(page)

        # Check login state
        state = self.whatsapp_controller.check_login_state(page)
        if state != "logged_in":
            self.status_changed.emit("Waiting for login...", "active")
            self._log("Waiting for WhatsApp Web login...")
            logged_in = self.whatsapp_controller.wait_for_login(
                page=page,
                timeout_sec=120,
                cancel_check=self.is_stop_requested,
                log_callback=self._log,
            )
            if self.is_stop_requested():
                self._handle_stop(sent_count, db)
                return
            if not logged_in:
                self.status_changed.emit("Error", "error")
                self._log("WhatsApp Web is not logged in. Please scan QR code first.", "error")
                self.error_occurred.emit("WhatsApp Web is not logged in. Please scan QR code.")
                db.save_history_entry(
                    phone_number=self.phone_number,
                    repeat_count=self.repeat_count,
                    delay=self.delay_seconds,
                    status="Failed (Not Logged In)",
                    message_preview=self.message,
                )
                return

        self._log("WhatsApp is ready.", "info")

        if self.is_stop_requested():
            self._handle_stop(sent_count, db)
            return

        # Open chat
        self.status_changed.emit("Opening chat...", "active")
        chat_opened, chat_err = self.whatsapp_controller.open_chat_for_phone(
            page=page,
            phone_number=self.phone_number,
            timeout_sec=45,
            cancel_check=self.is_stop_requested,
            log_callback=self._log,
        )

        if self.is_stop_requested():
            self._handle_stop(sent_count, db)
            return

        if not chat_opened:
            self.status_changed.emit("Error", "error")
            self._log(f"Could not open chat: {chat_err}", "error")
            self.error_occurred.emit(chat_err)
            db.save_history_entry(
                phone_number=self.phone_number,
                repeat_count=self.repeat_count,
                delay=self.delay_seconds,
                status=f"Failed (Chat Error: {chat_err})",
                message_preview=self.message,
            )
            return

        self._log("Chat opened. Starting repeat sequence...", "info")

        # Repeat message loop
        for idx in range(1, self.repeat_count + 1):
            if self.is_stop_requested():
                self._handle_stop(sent_count, db)
                return

            self.status_changed.emit("Sending message...", "active")
            self._log(f"Sending message {idx}/{self.repeat_count}...", "info")

            success, err_msg = self.whatsapp_controller.send_message(
                page=page,
                message=self.message,
                cancel_check=self.is_stop_requested,
                log_callback=self._log,
            )

            if self.is_stop_requested():
                self._handle_stop(sent_count, db)
                return

            if not success:
                self.status_changed.emit("Error", "error")
                self._log(f"Failed to send message {idx}: {err_msg}", "error")
                self.error_occurred.emit(f"Failed to send message {idx}/{self.repeat_count}: {err_msg}")
                db.save_history_entry(
                    phone_number=self.phone_number,
                    repeat_count=self.repeat_count,
                    delay=self.delay_seconds,
                    status=f"Failed at {sent_count}/{self.repeat_count}",
                    message_preview=self.message,
                )
                return

            sent_count += 1
            self.progress.emit(sent_count, self.repeat_count)

            # Wait delay before next message (if not the last message)
            if idx < self.repeat_count:
                uninterrupted = self._sleep_interruptible(self.delay_seconds)
                if not uninterrupted or self.is_stop_requested():
                    self._handle_stop(sent_count, db)
                    return

        # All completed
        self.status_changed.emit("Completed", "success")
        self._log("Completed sending all messages successfully.", "success")
        db.save_history_entry(
            phone_number=self.phone_number,
            repeat_count=self.repeat_count,
            delay=self.delay_seconds,
            status=f"Completed ({sent_count}/{self.repeat_count})",
            message_preview=self.message,
        )
        self.finished_all.emit(sent_count)

    def _handle_stop(self, sent_count: int, db) -> None:
        """Handles stop state cleanly."""
        self.status_changed.emit("Stopped", "stopped")
        self._log(f"Stopped by user. (Sent: {sent_count}/{self.repeat_count})", "warning")
        db.save_history_entry(
            phone_number=self.phone_number,
            repeat_count=self.repeat_count,
            delay=self.delay_seconds,
            status=f"Stopped ({sent_count}/{self.repeat_count})",
            message_preview=self.message,
        )
        self.stopped.emit(sent_count)
