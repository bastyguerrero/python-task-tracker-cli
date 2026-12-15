# Python Task Tracker CLI

A command-line task management application built with Python. Create, view, search, complete, and delete tasks directly from your terminal.

## Features

- Add new tasks
- View all tasks in a formatted table
- Search tasks by title (case-insensitive)
- Mark tasks as completed
- Delete tasks
- View task statistics
- Automatically save tasks using JSON
- Validate task data before saving

## Technologies Used

- Python 3
- JSON
- argparse
- unittest
- Git and GitHub

## Project Structure

```text
python-task-tracker-cli/
├── main.py
├── task_manager.py
├── test_task_manager.py
├── README.md
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3 installed on your computer.

### Installation

Clone the repository:

```bash
git clone https://github.com/bastyguerrero/python-task-tracker-cli.git
```

Navigate into the project directory:

```bash
cd python-task-tracker-cli
```

## Usage

### Add a task

```bash
python main.py add "Learn Python"
```

### List all tasks

```bash
python main.py list
```

### Search tasks

Search by a word or part of a task title:

```bash
python main.py search Python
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

### Display available commands

```bash
python main.py --help
```

## Running Tests

This project uses Python's built-in `unittest` framework.

Run all automated tests:

```bash
python -m unittest -v
```

The test suite covers:

- Task creation and retrieval
- Task completion and deletion
- Input validation
- Task ID validation
- Duplicate task IDs
- Malformed task records
- Case-insensitive task searching
- Empty search queries
- Task statistics
- JSON loading and saving

No additional testing dependencies are required.

## What I Learned

- Python functions and modules
- Command-line application development
- JSON file handling
- CRUD operations
- Input validation
- Exception handling
- Unit testing
- Version control using Git

## Future Improvements

- Add task priorities
- Add task deadlines
- Filter tasks by completion status
- Add automated GitHub Actions testing

## Author

Created as a personal Python learning project.
