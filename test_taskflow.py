import project_manager
import task_manager
import storage
import utils


def test_generate_project_id_empty():
    assert project_manager.generate_project_id([]) == 1


def test_generate_project_id_existing_projects():
    projects = [
        {"id": 1, "name": "Project One"},
        {"id": 4, "name": "Project Four"},
    ]

    assert project_manager.generate_project_id(projects) == 5


def test_generate_task_id_empty():
    assert task_manager.generate_task_id([]) == 1


def test_generate_task_id_existing_tasks():
    tasks = [
        {"id": 1, "title": "Task One"},
        {"id": 3, "title": "Task Three"},
    ]

    assert task_manager.generate_task_id(tasks) == 4


def test_get_project_name(monkeypatch):
    projects = [
        {"id": 1, "name": "Website Project"},
        {"id": 2, "name": "Python Project"},
    ]

    monkeypatch.setattr(project_manager, "load_projects", lambda: projects)

    assert project_manager.get_project_name(1) == "Website Project"
    assert project_manager.get_project_name(2) == "Python Project"
    assert project_manager.get_project_name(99) == "Unknown"


def test_save_and_load_json(tmp_path):
    file_path = tmp_path / "test_data.json"

    data = [
        {
            "id": 1,
            "name": "TaskFlow",
            "status": "Active"
        }
    ]

    assert storage.save_json(str(file_path), data) is True
    assert storage.load_json(str(file_path)) == data


def test_get_valid_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "High")

    result = utils.get_valid_input(
        "Priority: ",
        valid_options=["Low", "Medium", "High"]
    )

    assert result == "High"


def test_get_yes_no_yes(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "yes")

    assert utils.get_yes_no("Continue? ") is True


def test_get_yes_no_no(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "no")

    assert utils.get_yes_no("Continue? ") is False