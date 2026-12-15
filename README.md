# Python Task Tracker CLI

A simple command-line task management application built with Python. This project allows users to create, view, complete, and delete tasks directly from their terminal.

## Features

- Add new tasks
- View all tasks
- Mark tasks as completed
- Delete tasks
- Automatically save tasks using JSON
- Persistent task storage

## Technologies Used

- Python 3
- JSON
- argparse
- Git and GitHub

## Project Structure

```text
python-task-tracker-cli/
├── main.py
├── task_manager.py
├── README.md
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3 installed on your computer.

### Installation

1. Clone this repository:

```bash
git clone git clone https://github.com/bastyguerrero/python-task-tracker-cli.git
```

2. Navigate into the project directory:

```bash
cd python-task-tracker-cli
```

### Usage

Add a task:

```bash
python main.py add "Learn Python"
```

View all tasks:

```bash
python main.py list
```

Complete a task:

```bash
python main.py complete 1
```

Delete a task:

```bash
python main.py delete 1
```

Display available commands:

```bash
python main.py --help
```

## Running Tests

This project uses Python's built-in `unittest` framework.

To run all automated tests, execute:

```bash
python -m unittest -v
```

The test suite checks:

- Task creation and retrieval
- Task completion and deletion
- Invalid and empty task titles
- Invalid task IDs
- Duplicate task IDs
- Malformed task records
- JSON loading and saving
- Invalid saved data

No additional testing dependencies are required.

## What I Learned

- Python functions and modules
- Command-line application development
- JSON file handling
- CRUD operations
- Exception handling
- Version control using Git

## Future Improvements

- Add task priorities
- Add task deadlines
- Search and filter tasks
- Add automated unit tests

## Author

Created as a personal Python learning project.