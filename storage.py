import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PROJECTS_FILE = os.path.join(DATA_DIR, "projects.json")
TASKS_FILE = os.path.join(DATA_DIR, "tasks.json")


def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def load_json(file_path):
    ensure_data_dir()
    try:
        if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return []
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def save_json(file_path, data):
    ensure_data_dir()
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception:
        return False


def load_projects():
    return load_json(PROJECTS_FILE)


def save_projects(projects):
    return save_json(PROJECTS_FILE, projects)


def load_tasks():
    return load_json(TASKS_FILE)


def save_tasks(tasks):
    return save_json(TASKS_FILE, tasks)
