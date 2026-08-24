# TaskFlow

TaskFlow is a Python command-line application designed to help users organize and manage their daily tasks efficiently.

## Features

- Create and manage projects
- Add and manage tasks
- Organize tasks by project
- Update task information
- Mark tasks as completed
- Store data locally using JSON
- Load saved data when the application starts
- Input validation and error handling
- Logging for important application events
- Modular Python architecture

## Project Structure

TaskFlow/
├── data/
│   ├── projects.json
│   └── tasks.json
├── logger.py
├── main.py
├── project_manager.py
├── storage.py
├── task_manager.py
├── utils.py
├── DESIGN.md
├── README.md
└── .gitignore

## Technologies

- Python 3
- JSON
- File I/O
- Exception handling
- Logging
- Modular programming

## How to Run

Make sure Python 3 is installed.

Clone the repository:

    git clone https://github.com/miladpourjamshid/taskflow.git

Navigate to the project directory:

    cd taskflow

Run the application:

    python3 main.py

## Data Storage

TaskFlow stores application data locally in JSON files inside the data directory.

This allows projects and tasks to remain available when the application is closed and started again.

## Project Goals

The goal of TaskFlow is to demonstrate practical Python programming skills through a complete command-line application.

The project demonstrates:

- Functions and modular design
- Lists and dictionaries
- File input and output
- JSON data storage
- Input validation
- Exception handling
- Logging
- Separation of responsibilities
- Building a practical Python application

## Future Improvements

Possible future improvements include:

- Task priorities
- Due dates
- Task search
- Task sorting
- Improved command-line interface
- Unit tests
- SQLite database support
- Web-based user interface


## Tests

The project includes automated unit tests using pytest.

All 9 tests currently pass successfully.

To run the tests:

```bash
pytest

## Author

Milad Pourjamshid

GitHub: https://github.com/miladpourjamshid