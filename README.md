[README.md](https://github.com/user-attachments/files/31269667/README.md)
# WhatsApp Message Repeater

A sleek, modern Python desktop application for personal WhatsApp messaging automation. Built with **PySide6** and **Playwright (Chromium)**.

---

## ⚠️ Responsible Use Notice

This application is strictly designed for **personal and consensual communication automation** (e.g., testing your own endpoints, repeating reminders to family or friends with their consent).

- **Do NOT** use this application for bulk messaging, unsolicited marketing, harassment, or spamming.
- High-frequency automated messaging violates WhatsApp's Terms of Service and may result in temporary or permanent restriction of your WhatsApp account.
- This application does **not** include contact scraping, CAPTCHA bypassing, proxy rotation, account harvesting, or anti-ban evasion mechanisms.

---

## Features

- **Modern Dark-Themed UI**: Polished interface with responsive cards, emerald WhatsApp accent colors, and glowing focus states.
- **Persistent WhatsApp Session**: Log in once via QR code; your session is safely preserved locally in your user profile.
- **Real-Time Progress & Status**: Dynamic status indicators (`Waiting...`, `Opening WhatsApp...`, `Waiting for login...`, `Sending message...`, `Completed`, `Stopped`, `Error`) and live percentage progress bar.
- **Safety Safeguards**: Confirmation popup when sending more than 10 repeated messages to prevent accidental bursts.
- **Multi-Line Message Support**: Clean formatting and newline support in chat inputs.
- **Non-Blocking Architecture**: Background `QThread` ensures the GUI remains responsive at all times.
- **Instant Interrupt**: The **Stop** button halts execution immediately between messages and steps.
- **Settings & Run History**: Automatically remembers last-used delay, repeat count, and phone number via local SQLite storage.
- **Modular Automation Layer**: All WhatsApp Web selectors are isolated in `automation/whatsapp.py` with multiple fallbacks for maintainability.

---

## Project Structure

```
whatsapp_repeater/
│
├── main.py                     # Main application entry point
├── requirements.txt            # Python dependencies
├── README.md                   # Setup guide and documentation
│
├── ui/
│   ├── __init__.py
│   ├── main_window.py          # PySide6 GUI implementation
│   └── styles.py               # Dark theme QSS stylesheet & status badges
│
├── automation/
│   ├── __init__.py
│   ├── browser.py              # Playwright persistent context manager
│   └── whatsapp.py             # WhatsApp Web controller & modular selectors
│
├── workers/
│   ├── __init__.py
│   └── message_worker.py       # QThread background worker & signal routing
│
├── database/
│   ├── __init__.py
│   └── database.py             # SQLite settings & history manager
│
└── utils/
    ├── __init__.py
    ├── validators.py           # Input validation rules (phone, count, delay)
    └── logger.py               # Formatted timestamp logger ([HH:MM:SS])
```

---

## Installation & Setup

### 1. Prerequisites
- **Python 3.12+** installed on your system.

### 2. Create and Activate a Virtual Environment (Recommended)

#### On Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### On Linux / macOS:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Playwright Chromium Browser
Playwright requires downloading the Chromium browser binary:
```bash
playwright install chromium
```

---

## Running the Application

Launch the desktop app by executing:
```bash
python main.py
```

---

## How to Use

1. **Link Your WhatsApp (First Time Only)**:
   - Click the **"Open WhatsApp Web"** button.
   - A Chromium browser window will launch.
   - Scan the QR code using your WhatsApp mobile app (**Linked Devices** > **Link a device**).
   - Once logged in, your session is saved locally. You won't need to scan the QR code again.

2. **Configure Your Message**:
   - **Phone Number**: Enter the recipient's phone number including the country code (e.g., `+923001234567` or `+12025550192`).
   - **Message**: Enter the text message you wish to send. The character counter updates live.
   - **Repeat Count**: Select how many times to send (1 to 100).
   - **Delay**: Set the delay between each message in seconds (minimum 1.0s; 3.0s+ is recommended).

3. **Start Automation**:
   - Click **"Start"**.
   - If Repeat Count > 10, confirm the safety prompt.
   - Watch the progress bar and real-time activity log.

4. **Stop at Any Time**:
   - Click the **"Stop"** button to interrupt immediately.

---

## How Session Persistence Works

- Your browser profile is stored locally on your machine at:
  - **Windows**: `%LOCALAPPDATA%\WhatsAppRepeater\browser_profile\`
  - **Linux / macOS**: `~/.whatsapp_repeater/browser_profile/`
- Local SQLite database and settings are saved at:
  - **Windows**: `%LOCALAPPDATA%\WhatsAppRepeater\repeater.db`
  - **Linux / macOS**: `~/.whatsapp_repeater/repeater.db`
- The application uses Playwright's `launch_persistent_context` to preserve cookies, local storage, and IndexedDB cache. No login tokens or credentials are ever extracted, intercepted, or displayed.

---

## Updating Selectors

WhatsApp Web periodically updates its DOM structure. If an element selector changes in the future, all selectors are cleanly grouped in one dictionary in [`automation/whatsapp.py`](automation/whatsapp.py):

```python
SELECTORS = {
    "CHAT_LIST": [...],
    "QR_CODE": [...],
    "MESSAGE_INPUT": [...],
    "SEND_BUTTON": [...],
    "INVALID_PHONE_POPUP": [...],
    "SECURITY_CHALLENGE": [...],
}
```

You can add or modify fallback selectors in this dictionary without altering any business logic.

---

## Troubleshooting

- **WhatsApp Web shows QR Code again**:
  - WhatsApp sessions occasionally expire if unlinked from the phone app or inactive for extended periods. Simply scan the QR code once more.
- **"Phone number is invalid or not registered"**:
  - Verify that you included the full international country code and removed leading zeros (e.g. use `+923001234567` instead of `03001234567`).
- **Browser fails to launch**:
  - Run `playwright install chromium` in your activated environment to ensure the Chromium binary is downloaded.
- **Security Check / CAPTCHA appears**:
  - The automation will pause and inform you. Complete the security check manually in the Chromium window to proceed.
