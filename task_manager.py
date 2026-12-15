
import json
from pathlib import Path


DATA_FILE = Path(__file__).parent / "tasks.json"


def load_tasks():
    """Load tasks from the JSON file."""

    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            tasks = json.load(file)

        if not isinstance(tasks, list):
            raise ValueError("Invalid task data format.")

        return tasks

    except (json.JSONDecodeError, OSError) as error:
        raise RuntimeError(f"Unable to load tasks: {error}") from error


def save_tasks(tasks):
    """Save tasks to the JSON file."""

    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            json.dump(tasks, file, indent=4)

    except OSError as error:
        raise RuntimeError(f"Unable to save tasks: {error}") from error


def add_task(title):
    """Add a new task."""

    title = title.strip()

    if not title:
        raise ValueError("Task title cannot be empty.")

    if len(title) > 120:
        raise ValueError("Task title cannot exceed 120 characters.")

    tasks = load_tasks()

    new_id = max(
        (task["id"] for task in tasks),
        default=0
    ) + 1

    new_task = {
        "id": new_id,
        "title": title,
        "completed": False
    }

    tasks.append(new_task)
    save_tasks(tasks)

    return new_task


def get_tasks():
    """Return all tasks."""

    return load_tasks()


def complete_task(task_id):
    """Mark a task as completed."""

    tasks = load_tasks()

    for task in tasks:
        if task["id"] == task_id:
            if task["completed"]:
                return False

            task["completed"] = True
            save_tasks(tasks)
            return True

    raise ValueError(f"Task #{task_id} does not exist.")


def delete_task(task_id):
    """Delete a task."""

    tasks = load_tasks()

    updated_tasks = [
        task for task in tasks
        if task["id"] != task_id
    ]

    if len(updated_tasks) == len(tasks):
        raise ValueError(f"Task #{task_id} does not exist.")

    save_tasks(updated_tasks)
