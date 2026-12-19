# Python Task Tracker CLI

[![Tests](https://github.com/bastyguerrero/python-task-tracker-cli/actions/workflows/tests.yml/badge.svg)](https://github.com/bastyguerrero/python-task-tracker-cli/actions/workflows/tests.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A lightweight, zero-dependency command-line task manager built entirely with Python's standard library.

Create, view, search, complete, delete, and summarize personal tasks directly from your terminal, backed by validated, crash-safe JSON storage.

## Features

- **Full task lifecycle**: Add, list, search, complete, and delete tasks from the command line.
- **Task statistics**: View total, completed, and pending task counts at a glance.
- **Case-insensitive search**: Find matching tasks regardless of capitalization.
- **Strict validation**: Validates task titles, IDs, search queries, and persisted JSON records.
- **Crash-safe persistence**: Writes updates to a temporary file with `fsync` before atomically replacing `tasks.json`.
- **Zero third-party dependencies**: Runs on standard Python 3.10+ with an automated `unittest` suite.

## Requirements

- **Python 3.10 or newer**
- No third-party runtime dependencies

Verify your Python installation:

```bash
python --version
# or on macOS/Linux:
python3 --version
```

## Installation

Clone the repository and enter the project directory:

```bash
git clone https://github.com/bastyguerrero/python-task-tracker-cli.git
cd python-task-tracker-cli
```

## Usage

Run commands from the project directory (substitute `python3` if `python` is not mapped on your system):

### Command Reference

| Command | Description | Example |
|---|---|---|
| `add <title>` | Add a new task | `python main.py add "Learn Python"` |
| `list` | Display all tasks | `python main.py list` |
| `search <query>` | Case-insensitive title search | `python main.py search python` |
| `complete <id>` | Mark a task as completed | `python main.py complete 1` |
| `delete <id>` | Delete a task by ID | `python main.py delete 1` |
| `stats` | Display task counts | `python main.py stats` |
| `--help` | Show CLI help and options | `python main.py --help` |

### Example Session

```bash
$ python main.py add "Learn Python"
Task added successfully: #1

$ python main.py add "Read a book"
Task added successfully: #2

$ python main.py complete 2
Task #2 completed!

$ python main.py list

========== TASK TRACKER ==========
ID     STATUS     TITLE
--------------------------------------------------
1      PENDING    Learn Python
2      DONE       Read a book
--------------------------------------------------
Tasks displayed: 2

$ python main.py search python

========== SEARCH RESULTS ==========
ID     STATUS     TITLE
--------------------------------------------------
1      PENDING    Learn Python
--------------------------------------------------
Tasks displayed: 1

$ python main.py stats

========== TASK STATISTICS ==========
Total tasks: 2
Completed: 1
Pending: 1
=====================================

$ python main.py delete 1
Task #1 deleted successfully.
```

### Exit Codes

| Code | Meaning |
|---|---|
| `0` | Command succeeded |
| `1` | Validation, missing task, or storage error (details printed to `stderr`) |
| `2` | Invalid command-line arguments or usage error |

## Data Storage

Tasks are stored locally in `tasks.json` in the project directory:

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

- `tasks.json` is created automatically on the first save.
- `tasks.json` is listed in `.gitignore` so personal task data is not committed to Git.
- Every write is flushed and synced to a temporary file in the same directory before replacing `tasks.json` via `os.replace`, preventing partial writes or corruption.

## Running Tests

Run the full automated unit test suite:

```bash
python -m unittest discover -v
```

The test suite covers:

- **Core logic (`test_task_manager.py`)**: Input validation, boundary checks, `TypeError`/`ValueError` handling, CRUD operations, case-insensitive search, statistics, JSON schema validation, custom storage paths, missing/corrupt files, and temporary file cleanup on failed writes.
- **CLI interface (`test_main.py`)**: Argument parsing, table and statistics formatting, idempotent completion output, empty-state output, `stderr` error reporting, and exit codes.

## Project Structure

```text
python-task-tracker-cli/
├── .github/
│   └── workflows/
│       └── tests.yml
├── main.py
├── task_manager.py
├── test_main.py
├── test_task_manager.py
├── README.md
├── LICENSE
└── .gitignore
```

### File Responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Argument parsing, command dispatch, and terminal output formatting |
| `task_manager.py` | Typed task models, validation, CRUD operations, and atomic JSON persistence |
| `test_main.py` | Unit tests for the CLI commands, formatting, and exit codes |
| `test_task_manager.py` | Unit tests for task validation, persistence, and core operations |
| `.github/workflows/tests.yml` | GitHub Actions CI matrix across Python 3.10–3.13 |
| `README.md` | Project documentation |
| `.gitignore` | Files excluded from Git |
| `LICENSE` | MIT License text |

## Design & Validation Rules

- **Task IDs**: Positive integers only (`bool` values are rejected); new tasks use `max(existing_ids) + 1`.
- **Task titles**: Leading and trailing whitespace is trimmed; empty titles, control characters (such as newlines or tabs), and titles longer than 120 characters are rejected.
- **Search queries**: Trimmed and matched case-insensitively using `str.casefold()`; blank queries are rejected.
- **Idempotent completion**: Completing an already completed task returns `False` without rewriting `tasks.json`.
- **Schema integrity**: Stored JSON is strictly validated before use and before saving (exact required keys, valid types, trimmed titles, and unique IDs).
- **Testability**: All persistence functions accept an optional `data_file` `Path` parameter while keeping `DATA_FILE` as the default.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).
