"""Run the real program against a temporary copy, so user data is never touched."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import storage

SOURCE_DIR = Path(__file__).parent
MODULES = ["main", "project_manager", "task_manager", "storage", "logger", "utils"]
PROJECTS = [
    {"id": 1, "name": "One", "description": "", "created_at": "2026-01-01 10:00:00", "status": "Active"},
    {"id": 2, "name": "Two", "description": "", "created_at": "2026-01-01 10:00:00", "status": "Active"},
]


def make_task(task_id, project_id):
    return {
        "id": task_id,
        "project_id": project_id,
        "title": f"Task {task_id}",
        "description": "",
        "priority": "High",
        "status": "Todo",
        "deadline": "2027-01-01",
        "created_at": "2026-01-01 10:00:00",
    }


@pytest.fixture()
def app(tmp_path):
    for module in MODULES:
        shutil.copy(SOURCE_DIR / f"{module}.py", tmp_path)
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "projects.json").write_text(json.dumps(PROJECTS), encoding="utf-8")
    tasks = [make_task(1, 1), make_task(2, 2), make_task(3, 1)]
    (data_dir / "tasks.json").write_text(json.dumps(tasks), encoding="utf-8")
    return tmp_path


def run(app, *lines):
    return subprocess.run(
        [sys.executable, "main.py"],
        cwd=app,
        input="\n".join(lines) + "\n",
        capture_output=True,
        encoding="utf-8",
        timeout=20,
    )


def read(app, name):
    return json.loads((app / "data" / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("bad", ["not-a-date", "2026-02-30", "2026-1-5", "20260105"])
def test_add_task_asks_again_for_invalid_deadline(app, bad):
    result = run(
        app, "2", "1", "1", "New", "", "Low", bad, "2028-02-29", "", "8", "", "8"
    )
    assert result.returncode == 0, result.stderr
    assert read(app, "tasks.json")[-1]["deadline"] == "2028-02-29"


def test_edit_task_rejects_invalid_deadline(app):
    result = run(
        app, "2", "3", "1", "", "", "High", "tomorrow", "2028-01-01", "", "8", "", "8"
    )
    assert result.returncode == 0, result.stderr
    assert read(app, "tasks.json")[0]["deadline"] == "2028-01-01"


def test_edit_task_keeps_deadline_when_left_empty(app):
    result = run(app, "2", "3", "1", "Renamed", "", "High", "", "", "8", "", "8")
    assert result.returncode == 0, result.stderr
    task = read(app, "tasks.json")[0]
    assert (task["title"], task["deadline"]) == ("Renamed", "2027-01-01")


def test_edit_task_keeps_priority_when_left_empty(app):
    result = run(app, "2", "3", "1", "Renamed", "", "", "", "", "8", "", "8")
    assert result.returncode == 0, result.stderr
    task = read(app, "tasks.json")[0]
    assert (task["title"], task["priority"]) == ("Renamed", "High")


def test_edit_task_still_rejects_unknown_priority(app):
    result = run(app, "2", "3", "1", "", "", "Urgent", "Low", "", "", "8", "", "8")
    assert result.returncode == 0, result.stderr
    assert read(app, "tasks.json")[0]["priority"] == "Low"


def test_delete_project_deletes_only_its_tasks(app):
    result = run(app, "1", "5", "1", "y", "", "8", "", "8")
    assert result.returncode == 0, result.stderr
    assert "2 task(s)" in result.stdout
    assert [p["id"] for p in read(app, "projects.json")] == [2]
    assert [t["id"] for t in read(app, "tasks.json")] == [2]


def test_cancelled_project_deletion_keeps_everything(app):
    result = run(app, "1", "5", "1", "n", "", "8", "", "8")
    assert result.returncode == 0, result.stderr
    assert len(read(app, "projects.json")) == 2
    assert len(read(app, "tasks.json")) == 3


@pytest.mark.parametrize("content", [b"{broken", b'{"id": 1}', b"\xff\xfe\x00"])
def test_damaged_projects_file_is_never_overwritten(app, content):
    damaged = app / "data" / "projects.json"
    damaged.write_bytes(content)
    # Every input after the failed action is a valid main-menu choice.
    result = run(app, "1", "1", "", "8", "8", "8", "8")
    assert damaged.read_bytes() == content
    assert result.returncode == 0, result.stderr
    assert "projects.json" in result.stdout
    assert "Goodbye!" in result.stdout


def test_damaged_tasks_file_blocks_project_deletion(app):
    damaged = app / "data" / "tasks.json"
    damaged.write_bytes(b"[{")
    result = run(app, "1", "5", "1", "", "8")
    assert result.returncode == 0, result.stderr
    assert damaged.read_bytes() == b"[{"
    assert len(read(app, "projects.json")) == 2


def test_failed_save_keeps_previous_data(tmp_path):
    file_path = tmp_path / "data.json"
    assert storage.save_json(str(file_path), [{"id": 1}]) is True
    assert storage.save_json(str(file_path), [{"id": 2, "bad": object()}]) is False
    assert storage.load_json(str(file_path)) == [{"id": 1}]
    assert list(tmp_path.iterdir()) == [file_path]


def test_failed_project_save_restores_tasks(monkeypatch):
    import project_manager

    tasks = [make_task(1, 1), make_task(2, 2)]
    saved = []
    monkeypatch.setattr(project_manager, "load_projects", lambda: [dict(p) for p in PROJECTS])
    monkeypatch.setattr(project_manager, "load_tasks", lambda: list(tasks))
    monkeypatch.setattr(project_manager, "save_tasks", lambda data: saved.append(data) or True)
    monkeypatch.setattr(project_manager, "save_projects", lambda data: False)
    monkeypatch.setattr(project_manager, "log_event", lambda message: None)
    answers = iter(["1", "y"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    project_manager.delete_project()
    assert saved[-1] == tasks
