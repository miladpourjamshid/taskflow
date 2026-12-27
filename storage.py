import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PROJECTS_FILE = os.path.join(DATA_DIR, "projects.json")
TASKS_FILE = os.path.join(DATA_DIR, "tasks.json")


class StorageError(Exception):
    """Raised when a data file exists but cannot be read safely."""


def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def load_json(file_path):
    """Return the saved list, or an empty list if nothing has been saved yet.

    A damaged file raises StorageError instead of looking empty, because the
    next save would otherwise replace the user's data.
    """
    ensure_data_dir()
    try:
        if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
            return []
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as exc:
        raise StorageError(f"Cannot read '{file_path}': {exc}") from exc
    if not isinstance(data, list):
        raise StorageError(f"Cannot read '{file_path}': expected a list.")
    return data


def save_json(file_path, data):
    """Write to a temporary file first, so a failed save keeps the old data."""
    ensure_data_dir()
    temp_path = f"{file_path}.tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        os.replace(temp_path, file_path)
        return True
    except Exception:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return False


def load_projects():
    return load_json(PROJECTS_FILE)


def save_projects(projects):
    return save_json(PROJECTS_FILE, projects)


def load_tasks():
    return load_json(TASKS_FILE)


def save_tasks(tasks):
    return save_json(TASKS_FILE, tasks)
