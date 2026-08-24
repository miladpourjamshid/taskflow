import os
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(__file__), "data", "logs.txt")


def ensure_log_file():
    log_dir = os.path.dirname(LOG_FILE)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write("")


def log_event(message):
    ensure_log_file()
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {message}\n")
    except Exception:
        pass
