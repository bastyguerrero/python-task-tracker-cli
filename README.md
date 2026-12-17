
# Python Task Tracker CLI

A lightweight command-line task manager built with Python's standard library.

The application allows users to create, view, search, complete, and delete tasks directly from their terminal. Task data is stored locally in a JSON file.

## Features

- Add new tasks.
- View all existing tasks.
- Search tasks by title.
- Mark tasks as completed.
- Delete tasks by ID.
- Display task statistics.
- Store tasks using JSON persistence.
- Validate task input and stored data.
- Handle invalid input and file errors.
- Run automated unit tests.

## Requirements

- Python 3.10 or newer.
- No third-party runtime dependencies.

Check your Python version:

```bash
python --version
```

## Installation

Clone the repository:

```bash
git clone https://github.com/bastyguerrero/python-task-tracker-cli.git
```

Navigate to the project directory:

```bash
cd python-task-tracker-cli
```

## Usage

Run commands from the project directory.

### Add a task

```bash
python main.py add "Learn Python"
```

### View all tasks

```bash
python main.py list
```

### Search for a task

```bash
python main.py search python
```

Search is case-insensitive.

### Complete a task

```bash
python main.py complete 1
```

### Delete a task

```bash
python main.py delete 1
```

### View task statistics

```bash
python main.py stats
```

### View available commands

```bash
python main.py --help
```

## Example Output

```text
========== TASK TRACKER ==========
ID     STATUS     TITLE
--------------------------------------------------
1      PENDING    Learn Python
2      DONE       Read a book
--------------------------------------------------
Tasks displayed: 2
```

## Data Storage

Tasks are stored in a local JSON file named `tasks.json`.

Example:

```json
[
    {
        "id": 1,
        "title": "Learn Python",
        "completed": false
    },
    {
        "id": 2,
        "title": "Read a book",
        "completed": true
    }
]
```

The application creates the file when tasks are first saved.

Keep `tasks.json` if you want to preserve your task data. It is excluded from Git by default.

## Running Tests

Run the automated test suite:

```bash
python -m unittest discover -v
```

The tests cover:

- Task creation.
- Task validation.
- Task completion.
- Task deletion.
- Task searching.
- Task statistics.
- JSON loading and saving.
- Invalid and malformed data.
- Missing files.

## Project Structure

```text
python-task-tracker-cli/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── main.py
├── task_manager.py
├── test_task_manager.py
├── README.md
├── LICENSE
└── .gitignore
```

### File Responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Command-line interface |
| `task_manager.py` | Core task operations and JSON persistence |
| `test_task_manager.py` | Automated unit tests |
| `README.md` | Project documentation |
| `.gitignore` | Files excluded from Git |
| `.github/workflows/tests.yml` | Automated testing |

## Design Notes

- Task IDs must be positive integers.
- Task titles cannot be empty.
- Task titles have a maximum length of 120 characters.
- Search is case-insensitive.
- Completing an already completed task does not save unnecessary changes.
- JSON data is validated before being used.
- File updates use a temporary file before replacement.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).
