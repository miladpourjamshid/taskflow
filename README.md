# TaskFlow

> A modular Python command-line task and project management application.

[![Tests](https://github.com/miladpourjamshid/taskflow/actions/workflows/tests.yml/badge.svg)](https://github.com/miladpourjamshid/taskflow/actions/workflows/tests.yml)

TaskFlow is a practical Python application for organizing projects and tasks from the command line. It demonstrates modular application design, local persistence, validation, logging, reporting, filtering, sorting, backups, and automated testing.

## Why this project

I built TaskFlow to move beyond isolated Python exercises and practice designing a small application with separate responsibilities, persistent data, reusable utilities, and testable components.

## Features

- Create, view, edit, search, and delete projects
- Create, edit, delete, and organize tasks by project
- Change task status: Todo, In Progress, or Done
- Set task priority and deadlines
- Filter and search tasks by multiple criteria
- Sort tasks by deadline or priority
- Generate project and task reports
- Export reports to text files
- Back up local application data
- Persist data locally using JSON
- Input validation and error handling
- Application event logging
- Modular Python architecture
- Automated unit tests with pytest

## Architecture

```text
TaskFlow/
├── data/                  # Local application data
├── main.py                # Application entry point and reports
├── project_manager.py     # Project operations
├── task_manager.py        # Task operations
├── storage.py             # JSON persistence
├── logger.py              # Application event logging
├── utils.py               # Shared input/output helpers
├── test_taskflow.py       # Unit tests
├── test_data_integrity.py # End-to-end tests for saved data
└── README.md              # Project documentation
```

## Technologies

- Python 3
- pytest
- JSON / file I/O
- Exception handling
- Logging
- Modular programming
- GitHub Actions

## Getting Started

### Requirements

- Python 3.10+
- pip

### Run locally

```bash
git clone https://github.com/miladpourjamshid/taskflow.git
cd taskflow
python3 main.py
```

### Run tests

```bash
python3 -m pytest -q
```

Tests also run automatically on pushes and pull requests through GitHub Actions.

## Data storage

TaskFlow stores projects and tasks as JSON files in the local `data/` directory. This keeps the application lightweight and easy to inspect without requiring an external database.

If a data file is damaged, TaskFlow reports it and leaves the file unchanged so it can be repaired or restored from `data/backup/`. Deleting a project also deletes its tasks, after a confirmation that shows how many there are.

## Engineering concepts demonstrated

- Separation of concerns
- Reusable functions and modules
- Input validation
- Defensive error handling
- Persistent local storage
- Logging and operational events
- Search, filtering, and sorting
- Reporting and data aggregation
- Automated testing
- Continuous integration

## Future improvements

Potential next steps include:

- SQLite or PostgreSQL persistence
- REST API with FastAPI
- Web interface
- Authentication and user accounts
- Richer test coverage and fixtures
- Test coverage reporting

## License

[MIT](LICENSE)

## Author

**Milad Pourjamshid**

GitHub: https://github.com/miladpourjamshid
