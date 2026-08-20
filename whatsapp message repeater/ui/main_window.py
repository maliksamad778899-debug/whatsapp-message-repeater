"""Main window implementation for WhatsApp Message Repeater desktop application."""

from __future__ import annotations

import datetime
from typing import Optional

from PySide6.QtCore import Qt, QUrl, Slot
from PySide6.QtGui import QColor, QFont, QIcon, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from automation.browser import BrowserManager
from database.database import DatabaseManager, get_db_instance
from ui.styles import DARK_STYLE_SHEET, STATUS_BADGE_STYLES
from utils.logger import format_log_entry, get_timestamp_str, logger
from utils.validators import (
    validate_delay,
    validate_message,
    validate_phone_number,
    validate_repeat_count,
)
from workers.message_worker import AutomationTaskType, MessageWorker


class MainWindow(QMainWindow):
    """Modern dark-themed GUI for WhatsApp Message Repeater."""

    def __init__(self, db: Optional[DatabaseManager] = None) -> None:
        super().__init__()
        self.db = db or get_db_instance()
        self.browser_manager = BrowserManager()
        self.current_worker: Optional[MessageWorker] = None

        self.setWindowTitle("WhatsApp Message Repeater")
        self.resize(720, 840)
        self.setMinimumSize(600, 700)

        # Apply global dark stylesheet
        self.setStyleSheet(DARK_STYLE_SHEET)

        self._init_ui()
        self._load_saved_settings()

    def _init_ui(self) -> None:
        """Constructs all UI components and layouts."""
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(14)

        # Scroll Area for responsive sizing
        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(14)

        # 1. Header Section
        header_card = self._create_header_section()
        layout.addWidget(header_card)

        # 2. Responsible Use Notice
        notice_card = self._create_notice_section()
        layout.addWidget(notice_card)

        # 3. Input Form Section (Phone, Message, Count, Delay)
        form_card = self._create_form_section()
        layout.addWidget(form_card)

        # 4. Action Buttons
        buttons_card = self._create_buttons_section()
        layout.addWidget(buttons_card)

        # 5. Progress Section
        progress_card = self._create_progress_section()
        layout.addWidget(progress_card)

        # 6. Activity Log Section
        log_card = self._create_log_section()
        layout.addWidget(log_card)

        scroll_area.setWidget(container)
        main_layout.addWidget(scroll_area)

    def _create_header_section(self) -> QFrame:
        """Creates the header banner."""
        card = QFrame()
        card.setObjectName("cardFrame")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(4)

        title_layout = QHBoxLayout()
        title_icon = QLabel("💬")
        title_icon.setStyleSheet("font-size: 24px;")
        title_layout.addWidget(title_icon)

        title_text_layout = QVBoxLayout()
        title_text_layout.setSpacing(2)

        title_label = QLabel("WhatsApp Message Repeater")
        title_label.setObjectName("titleLabel")
        title_text_layout.addWidget(title_label)

        subtitle_label = QLabel("Personal WhatsApp automation")
        subtitle_label.setObjectName("subtitleLabel")
        title_text_layout.addWidget(subtitle_label)

        title_layout.addLayout(title_text_layout)
        title_layout.addStretch()

        layout.addLayout(title_layout)
        return card

    def _create_notice_section(self) -> QFrame:
        """Creates the responsible use notice card."""
        card = QFrame()
        card.setObjectName("noticeFrame")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(10)

        icon_label = QLabel("ℹ️")
        icon_label.setStyleSheet("font-size: 16px;")
        layout.addWidget(icon_label)

        notice_text = QLabel(
            "<b>Responsible Use Notice:</b> Intended strictly for personal and consensual messaging. "
            "Automated high-frequency messaging can violate WhatsApp terms and lead to account restrictions."
        )
        notice_text.setWordWrap(True)
        notice_text.setStyleSheet("font-size: 11.5px; color: #CBD5E1; line-height: 1.3;")
        layout.addWidget(notice_text, 1)

        return card

    def _create_form_section(self) -> QFrame:
        """Creates the main input form card."""
        card = QFrame()
        card.setObjectName("cardFrame")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        # Phone Number
        phone_label_layout = QHBoxLayout()
        phone_label = QLabel("Phone Number")
        phone_label.setObjectName("fieldLabel")
        phone_label_layout.addWidget(phone_label)
        phone_label_layout.addStretch()
        layout.addLayout(phone_label_layout)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+923001234567")
        self.phone_input.textChanged.connect(self._on_phone_changed)
        layout.addWidget(self.phone_input)

        phone_helper = QLabel("Enter recipient's full international number including country code (e.g. +923001234567 or +12025550192).")
        phone_helper.setObjectName("helperLabel")
        layout.addWidget(phone_helper)

        layout.addSpacing(4)

        # Message Content
        msg_header_layout = QHBoxLayout()
        msg_label = QLabel("Message")
        msg_label.setObjectName("fieldLabel")
        msg_header_layout.addWidget(msg_label)
        msg_header_layout.addStretch()

        self.char_counter_label = QLabel("Characters: 0")
        self.char_counter_label.setObjectName("charCounterLabel")
        msg_header_layout.addWidget(self.char_counter_label)
        layout.addLayout(msg_header_layout)

        self.message_input = QPlainTextEdit()
        self.message_input.setPlaceholderText("Type your message here...")
        self.message_input.setFixedHeight(95)
        self.message_input.textChanged.connect(self._on_message_text_changed)
        layout.addWidget(self.message_input)

        layout.addSpacing(4)

        # Repeat Count & Delay Grid
        grid_layout = QGridLayout()
        grid_layout.setHorizontalSpacing(16)
        grid_layout.setVerticalSpacing(6)

        # Repeat Count
        count_label = QLabel("Repeat Count")
        count_label.setObjectName("fieldLabel")
        grid_layout.addWidget(count_label, 0, 0)

        self.repeat_spin = QSpinBox()
        self.repeat_spin.setRange(1, 100)
        self.repeat_spin.setValue(1)
        self.repeat_spin.valueChanged.connect(self._on_repeat_count_changed)
        grid_layout.addWidget(self.repeat_spin, 1, 0)

        count_helper = QLabel("Range: 1 – 100 times")
        count_helper.setObjectName("helperLabel")
        grid_layout.addWidget(count_helper, 2, 0)

        # Delay
        delay_label = QLabel("Delay Between Messages")
        delay_label.setObjectName("fieldLabel")
        grid_layout.addWidget(delay_label, 0, 1)

        self.delay_spin = QDoubleSpinBox()
        self.delay_spin.setRange(1.0, 3600.0)
        self.delay_spin.setSingleStep(0.5)
        self.delay_spin.setDecimals(1)
        self.delay_spin.setSuffix(" sec")
        self.delay_spin.setValue(3.0)
        self.delay_spin.valueChanged.connect(self._on_delay_changed)
        grid_layout.addWidget(self.delay_spin, 1, 1)

        delay_helper = QLabel("Minimum 1.0s (3.0s+ recommended)")
        delay_helper.setObjectName("helperLabel")
        grid_layout.addWidget(delay_helper, 2, 1)

        layout.addLayout(grid_layout)

        # Delay Warning
        warning_box = QLabel("⚠️ Note: Repeated rapid messages can annoy recipients and may result in temporary account limits.")
        warning_box.setObjectName("warningLabel")
        warning_box.setWordWrap(True)
        layout.addWidget(warning_box)

        return card

    def _create_buttons_section(self) -> QWidget:
        """Creates the action buttons row."""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.open_web_btn = QPushButton("Open WhatsApp Web")
        self.open_web_btn.setObjectName("secondaryBtn")
        self.open_web_btn.setToolTip("Open WhatsApp Web in Chromium to link your device or verify login status")
        self.open_web_btn.clicked.connect(self._handle_open_whatsapp_web)
        layout.addWidget(self.open_web_btn)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.setObjectName("secondaryBtn")
        self.clear_btn.setToolTip("Clear message content and reset counters")
        self.clear_btn.clicked.connect(self._handle_clear_inputs)
        layout.addWidget(self.clear_btn)

        layout.addStretch()

        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.setEnabled(False)
        self.stop_btn.setToolTip("Safely abort sending messages")
        self.stop_btn.clicked.connect(self._handle_stop)
        layout.addWidget(self.stop_btn)

        self.start_btn = QPushButton("Start")
        self.start_btn.setObjectName("startBtn")
        self.start_btn.setToolTip("Begin repeating the message")
        self.start_btn.clicked.connect(self._handle_start)
        layout.addWidget(self.start_btn)

        return container

    def _create_progress_section(self) -> QFrame:
        """Creates the progress bar and status indicator card."""
        card = QFrame()
        card.setObjectName("cardFrame")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(10)

        header_row = QHBoxLayout()
        progress_title = QLabel("Progress")
        progress_title.setObjectName("sectionTitle")
        header_row.addWidget(progress_title)

        header_row.addStretch()

        self.status_badge = QLabel("Waiting...")
        self.status_badge.setStyleSheet(STATUS_BADGE_STYLES["waiting"])
        header_row.addWidget(self.status_badge)

        layout.addLayout(header_row)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        layout.addWidget(self.progress_bar)

        info_row = QHBoxLayout()
        self.sent_count_label = QLabel("Sent: 0 / 0")
        self.sent_count_label.setStyleSheet("font-weight: 600; color: #E2E8F0;")
        info_row.addWidget(self.sent_count_label)

        info_row.addStretch()
        layout.addLayout(info_row)

        return card

    def _create_log_section(self) -> QFrame:
        """Creates the activity log card."""
        card = QFrame()
        card.setObjectName("cardFrame")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(8)

        log_header = QHBoxLayout()
        log_title = QLabel("Activity Log")
        log_title.setObjectName("sectionTitle")
        log_header.addWidget(log_title)

        log_header.addStretch()

        copy_log_btn = QPushButton("Copy Log")
        copy_log_btn.setObjectName("ghostBtn")
        copy_log_btn.clicked.connect(self._handle_copy_log)
        log_header.addWidget(copy_log_btn)

        clear_log_btn = QPushButton("Clear Log")
        clear_log_btn.setObjectName("ghostBtn")
        clear_log_btn.clicked.connect(self._handle_clear_log)
        log_header.addWidget(clear_log_btn)

        layout.addLayout(log_header)

        self.log_text_edit = QTextEdit()
        self.log_text_edit.setObjectName("activityLog")
        self.log_text_edit.setReadOnly(True)
        self.log_text_edit.setFixedHeight(150)
        layout.addWidget(self.log_text_edit)

        # Initial log message
        self.append_log("Application initialized. Ready to automate personal messages.")

        return card

    # ================= UI Event Handlers =================

    def _on_phone_changed(self, text: str) -> None:
        self.db.set_setting("last_phone_number", text.strip())

    def _on_repeat_count_changed(self, val: int) -> None:
        self.db.set_setting("last_repeat_count", val)

    def _on_delay_changed(self, val: float) -> None:
        self.db.set_setting("last_delay", val)

    def _on_message_text_changed(self) -> None:
        text = self.message_input.toPlainText()
        self.char_counter_label.setText(f"Characters: {len(text)}")

    def _load_saved_settings(self) -> None:
        """Loads settings previously persisted in SQLite."""
        saved_phone = self.db.get_setting("last_phone_number", "")
        if saved_phone:
            self.phone_input.setText(saved_phone)

        saved_count = self.db.get_setting("last_repeat_count", 1)
        try:
            self.repeat_spin.setValue(int(saved_count))
        except Exception:
            self.repeat_spin.setValue(1)

        saved_delay = self.db.get_setting("last_delay", 3.0)
        try:
            self.delay_spin.setValue(float(saved_delay))
        except Exception:
            self.delay_spin.setValue(3.0)

    def append_log(self, message: str, level: str = "info") -> None:
        """Appends a color-coded timestamped log to the activity viewer."""
        color_map = {
            "info": "#94A3B8",
            "active": "#38BDF8",
            "success": "#34D399",
            "warning": "#FBBF24",
            "error": "#F87171",
        }
        color = color_map.get(level, "#94A3B8")
        timestamp = get_timestamp_str()
        html_entry = f'<span style="color:#64748B;">{timestamp}</span> <span style="color:{color};">{message}</span><br>'

        self.log_text_edit.moveCursor(QTextCursor.End)
        self.log_text_edit.insertHtml(html_entry)
        self.log_text_edit.moveCursor(QTextCursor.End)

    def update_status(self, text: str, status_type: str) -> None:
        """Updates the status badge text and style."""
        self.status_badge.setText(text)
        style = STATUS_BADGE_STYLES.get(status_type, STATUS_BADGE_STYLES["waiting"])
        self.status_badge.setStyleSheet(style)

    def set_inputs_enabled(self, enabled: bool) -> None:
        """Enables or disables form inputs during automation runs."""
        self.phone_input.setEnabled(enabled)
        self.message_input.setEnabled(enabled)
        self.repeat_spin.setEnabled(enabled)
        self.delay_spin.setEnabled(enabled)
        self.open_web_btn.setEnabled(enabled)
        self.clear_btn.setEnabled(enabled)
        self.start_btn.setEnabled(enabled)
        self.stop_btn.setEnabled(not enabled)

    # ================= Action Slots =================

    @Slot()
    def _handle_open_whatsapp_web(self) -> None:
        """Launches WhatsApp Web so user can scan QR or view chats."""
        if self.current_worker and self.current_worker.isRunning():
            return

        self.set_inputs_enabled(False)
        self.update_status("Opening WhatsApp...", "active")

        self.current_worker = MessageWorker(
            task_type=AutomationTaskType.OPEN_BROWSER_ONLY,
            browser_manager=self.browser_manager,
            parent=self,
        )
        self.current_worker.status_changed.connect(self.update_status)
        self.current_worker.log_emitted.connect(self.append_log)
        self.current_worker.browser_ready.connect(lambda: self.set_inputs_enabled(True))
        self.current_worker.stopped.connect(lambda count: self.set_inputs_enabled(True))
        self.current_worker.error_occurred.connect(self._on_worker_error)
        self.current_worker.start()

    @Slot()
    def _handle_start(self) -> None:
        """Validates inputs, prompts confirmation if needed, and starts repeater."""
        phone_raw = self.phone_input.text()
        message = self.message_input.toPlainText()
        repeat_count = self.repeat_spin.value()
        delay = self.delay_spin.value()

        # 1. Validation
        is_phone_valid, clean_phone, phone_msg = validate_phone_number(phone_raw)
        if not is_phone_valid:
            QMessageBox.warning(self, "Invalid Phone Number", phone_msg)
            self.phone_input.setFocus()
            return

        is_msg_valid, msg_err = validate_message(message)
        if not is_msg_valid:
            QMessageBox.warning(self, "Empty Message", msg_err)
            self.message_input.setFocus()
            return

        is_count_valid, count_err = validate_repeat_count(repeat_count)
        if not is_count_valid:
            QMessageBox.warning(self, "Invalid Repeat Count", count_err)
            return

        is_delay_valid, delay_err = validate_delay(delay)
        if not is_delay_valid:
            QMessageBox.warning(self, "Invalid Delay", delay_err)
            return

        # 2. Safety confirmation for repeat count > 10
        if repeat_count > 10:
            reply = QMessageBox.question(
                self,
                "Confirmation: High Repeat Count",
                f"You are about to send the same message {repeat_count} times to +{clean_phone}.\n\n"
                "Are you sure you want to continue?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                self.append_log("Operation cancelled by user before starting.", "warning")
                return

        # 3. Prepare UI state
        self.set_inputs_enabled(False)
        self.progress_bar.setValue(0)
        self.sent_count_label.setText(f"Sent: 0 / {repeat_count}")
        self.update_status("Opening WhatsApp...", "active")

        # 4. Launch Worker
        self.current_worker = MessageWorker(
            task_type=AutomationTaskType.SEND_MESSAGES,
            browser_manager=self.browser_manager,
            phone_number=clean_phone,
            message=message,
            repeat_count=repeat_count,
            delay_seconds=delay,
            parent=self,
        )
        self.current_worker.progress.connect(self._on_worker_progress)
        self.current_worker.status_changed.connect(self.update_status)
        self.current_worker.log_emitted.connect(self.append_log)
        self.current_worker.finished_all.connect(self._on_worker_completed)
        self.current_worker.stopped.connect(self._on_worker_stopped)
        self.current_worker.error_occurred.connect(self._on_worker_error)
        self.current_worker.start()

    @Slot()
    def _handle_stop(self) -> None:
        """Stops the active worker immediately."""
        if self.current_worker and self.current_worker.isRunning():
            self.append_log("Requesting immediate stop...", "warning")
            self.current_worker.request_stop()
            self.stop_btn.setEnabled(False)

    @Slot()
    def _handle_clear_inputs(self) -> None:
        """Clears message text and resets progress view."""
        self.message_input.clear()
        self.progress_bar.setValue(0)
        self.sent_count_label.setText("Sent: 0 / 0")
        self.update_status("Waiting...", "waiting")
        self.append_log("Inputs cleared.")

    @Slot()
    def _handle_clear_log(self) -> None:
        """Clears activity log window."""
        self.log_text_edit.clear()

    @Slot()
    def _handle_copy_log(self) -> None:
        """Copies plain text log to system clipboard."""
        plain_text = self.log_text_edit.toPlainText()
        clipboard = QApplication.clipboard()
        clipboard.setText(plain_text)
        self.append_log("Activity log copied to clipboard.")

    # ================= Worker Callbacks =================

    @Slot(int, int)
    def _on_worker_progress(self, current: int, total: int) -> None:
        pct = int((current / total) * 100) if total > 0 else 0
        self.progress_bar.setValue(pct)
        self.sent_count_label.setText(f"Sent: {current} / {total}")

    @Slot(int)
    def _on_worker_completed(self, total: int) -> None:
        self.progress_bar.setValue(100)
        self.sent_count_label.setText(f"Sent: {total} / {total}")
        self.set_inputs_enabled(True)
        QMessageBox.information(
            self,
            "Success",
            f"Successfully sent all {total} messages!",
        )

    @Slot(int)
    def _on_worker_stopped(self, sent_count: int) -> None:
        self.set_inputs_enabled(True)

    @Slot(str)
    def _on_worker_error(self, error_msg: str) -> None:
        self.set_inputs_enabled(True)
        QMessageBox.critical(
            self,
            "WhatsApp Automation Error",
            f"An error occurred during automation:\n\n{error_msg}",
        )

    def closeEvent(self, event) -> None:
        """Safely cleans up background worker and browser session on close."""
        if self.current_worker and self.current_worker.isRunning():
            self.current_worker.request_stop()
            self.current_worker.wait(3000)

        self.browser_manager.close()
        event.accept()
