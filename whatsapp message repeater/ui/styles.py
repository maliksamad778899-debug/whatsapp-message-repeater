"""Modern dark theme stylesheet and styling tokens for WhatsApp Message Repeater."""

DARK_STYLE_SHEET = """
/* Global Window & Fonts */
QMainWindow, QWidget {
    background-color: #0E121A;
    color: #E2E8F0;
    font-family: "Segoe UI", "SF Pro Display", -apple-system, Roboto, Helvetica, sans-serif;
    font-size: 13px;
}

/* Scroll Area & Viewport */
QScrollArea {
    border: none;
    background-color: transparent;
}
QScrollArea > QWidget > QWidget {
    background-color: transparent;
}

/* Container Cards */
QFrame#cardFrame {
    background-color: #171D28;
    border: 1px solid #232B3B;
    border-radius: 12px;
}

QFrame#noticeFrame {
    background-color: #1C2333;
    border: 1px solid #2B374E;
    border-left: 4px solid #FFB020;
    border-radius: 8px;
}

/* Labels */
QLabel {
    color: #CBD5E1;
}

QLabel#titleLabel {
    font-size: 20px;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: 0.3px;
}

QLabel#subtitleLabel {
    font-size: 13px;
    color: #00C49F;
    font-weight: 500;
}

QLabel#sectionTitle {
    font-size: 14px;
    font-weight: 600;
    color: #F1F5F9;
}

QLabel#fieldLabel {
    font-size: 12px;
    font-weight: 600;
    color: #94A3B8;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QLabel#helperLabel {
    font-size: 11px;
    color: #64748B;
}

QLabel#warningLabel {
    font-size: 11px;
    color: #F59E0B;
    font-weight: 500;
}

QLabel#charCounterLabel {
    font-size: 11px;
    color: #64748B;
}

/* Text & Spin Inputs */
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox {
    background-color: #10151E;
    border: 1px solid #283244;
    border-radius: 8px;
    padding: 8px 12px;
    color: #F8FAFC;
    font-size: 13px;
    selection-background-color: #00A884;
    selection-color: #FFFFFF;
}

QLineEdit:hover, QTextEdit:hover, QPlainTextEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover {
    border: 1px solid #3B4862;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #00A884;
    background-color: #121824;
}

QLineEdit:disabled, QTextEdit:disabled, QPlainTextEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {
    background-color: #0A0D14;
    border: 1px solid #1C2330;
    color: #475569;
}

/* SpinBox Buttons */
QSpinBox::up-button, QDoubleSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid #283244;
    border-bottom: 1px solid #283244;
    border-top-right-radius: 7px;
    background-color: #171D28;
}

QSpinBox::down-button, QDoubleSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 20px;
    border-left: 1px solid #283244;
    border-bottom-right-radius: 7px;
    background-color: #171D28;
}

QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
    background-color: #232B3B;
}

/* Buttons */
QPushButton {
    font-weight: 600;
    font-size: 13px;
    border-radius: 8px;
    padding: 9px 18px;
    outline: none;
}

/* Primary Action Button (Start) */
QPushButton#startBtn {
    background-color: #00A884;
    color: #FFFFFF;
    border: none;
}
QPushButton#startBtn:hover {
    background-color: #02C39A;
}
QPushButton#startBtn:pressed {
    background-color: #008F6F;
}
QPushButton#startBtn:disabled {
    background-color: #153830;
    color: #527A71;
}

/* Danger Action Button (Stop) */
QPushButton#stopBtn {
    background-color: #E11D48;
    color: #FFFFFF;
    border: none;
}
QPushButton#stopBtn:hover {
    background-color: #F43F5E;
}
QPushButton#stopBtn:pressed {
    background-color: #BE123C;
}
QPushButton#stopBtn:disabled {
    background-color: #2F1720;
    color: #693240;
}

/* Secondary Button (Open WhatsApp / Clear / Log buttons) */
QPushButton#secondaryBtn {
    background-color: #202736;
    color: #E2E8F0;
    border: 1px solid #2F394E;
}
QPushButton#secondaryBtn:hover {
    background-color: #2A3347;
    border: 1px solid #414E69;
}
QPushButton#secondaryBtn:pressed {
    background-color: #181E2B;
}
QPushButton#secondaryBtn:disabled {
    background-color: #131722;
    border: 1px solid #1E2433;
    color: #475569;
}

QPushButton#ghostBtn {
    background-color: transparent;
    color: #94A3B8;
    border: none;
    padding: 4px 8px;
    font-size: 11px;
}
QPushButton#ghostBtn:hover {
    color: #E2E8F0;
    background-color: #202736;
    border-radius: 4px;
}

/* Progress Bar */
QProgressBar {
    background-color: #10151E;
    border: 1px solid #232B3B;
    border-radius: 7px;
    height: 14px;
    text-align: center;
    color: #F8FAFC;
    font-size: 10px;
    font-weight: bold;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #00A884, stop:1 #25D366);
    border-radius: 6px;
}

/* Activity Log Viewer */
QTextEdit#activityLog {
    background-color: #0A0D14;
    border: 1px solid #1F2736;
    border-radius: 8px;
    color: #94A3B8;
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 11.5px;
    line-height: 1.4;
    padding: 8px;
}

/* Scrollbars */
QScrollBar:vertical {
    border: none;
    background: #0E121A;
    width: 8px;
    margin: 2px 0 2px 0;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #2A3347;
    min-height: 25px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #3E4B66;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}
"""

STATUS_BADGE_STYLES = {
    "waiting": """
        QLabel {
            background-color: #1E2533;
            color: #94A3B8;
            border: 1px solid #2B3549;
            border-radius: 6px;
            padding: 3px 10px;
            font-weight: 600;
            font-size: 11px;
        }
    """,
    "active": """
        QLabel {
            background-color: #0E2E28;
            color: #2DD4BF;
            border: 1px solid #134E4A;
            border-radius: 6px;
            padding: 3px 10px;
            font-weight: 600;
            font-size: 11px;
        }
    """,
    "success": """
        QLabel {
            background-color: #064E3B;
            color: #34D399;
            border: 1px solid #059669;
            border-radius: 6px;
            padding: 3px 10px;
            font-weight: 600;
            font-size: 11px;
        }
    """,
    "stopped": """
        QLabel {
            background-color: #451A03;
            color: #FBBF24;
            border: 1px solid #78350F;
            border-radius: 6px;
            padding: 3px 10px;
            font-weight: 600;
            font-size: 11px;
        }
    """,
    "error": """
        QLabel {
            background-color: #4C0519;
            color: #FB7185;
            border: 1px solid #9F1239;
            border-radius: 6px;
            padding: 3px 10px;
            font-weight: 600;
            font-size: 11px;
        }
    """,
}
