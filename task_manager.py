import json
import os
import tempfile
from pathlib import Path

DATA_FILE = Path(__file__).parent / "tasks.json"
MAX_TITLE_LENGTH = 120


def validate_task_title(title):
    """Validate and normalize a task title."""
    if not isinstance(title, str):
        raise ValueError("Task title must be a string.")

    title = title.strip()

    if not title:
        raise ValueError("Task title cannot be empty.")
    if len(title) > MAX_TITLE_LENGTH:
        raise ValueError(
            f"Task title cannot exceed {MAX_TITLE_LENGTH} characters."
        )

    return title


def validate_task_id(task_id):
    """Validate a task ID."""
    if isinstance(task_id, bool) or not isinstance(task_id, int):
        raise ValueError("Task ID must be an integer.")

    if task_id <= 0:
        raise ValueError("Task ID must be greater than zero.")


def validate_search_query(query):
    """Validate and normalize a task search query."""
    if not isinstance(query, str):
        raise ValueError("Search query must be a string.")

    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty.")

    return query


def validate_tasks(tasks):
    """Validate the structure and contents of task records."""
    if not isinstance(tasks, list):
        raise ValueError("Task data must be a list.")

    seen_ids = set()
    required_keys = {"id", "title", "completed"}

    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            raise ValueError(
                f"Task at position {index} must be an object."
            )

        if set(task.keys()) != required_keys:
            raise ValueError(
                f"Task at position {index} has invalid fields."
            )

        task_id = task["id"]
        title = task["title"]
        completed = task["completed"]

        validate_task_id(task_id)

        normalized_title = validate_task_title(title)
        if normalized_title != title:
            raise ValueError(
                f"Task #{task_id} has an invalid title format."
            )

        if not isinstance(completed, bool):
            raise ValueError(
                f"Task #{task_id} must have a boolean completed value."
            )

        if task_id in seen_ids:
            raise ValueError(f"Duplicate task ID: {task_id}.")

        seen_ids.add(task_id)


def load_tasks():
    """Load and validate tasks from the JSON file."""
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            tasks = json.load(file)

        validate_tasks(tasks)
        return tasks

    except (json.JSONDecodeError, OSError, ValueError) as error:
        raise RuntimeError(f"Unable to load tasks: {error}") from error


def save_tasks(tasks):
    """Validate and safely save tasks to the JSON file."""
    validate_tasks(tasks)

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=DATA_FILE.parent,
            prefix=f".{DATA_FILE.name}.",
            suffix=".tmp",
            delete=False
        ) as file:
            temporary_path = Path(file.name)
            json.dump(tasks, file, indent=4)

        os.replace(temporary_path, DATA_FILE)

    except OSError as error:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass

        raise RuntimeError(f"Unable to save tasks: {error}") from error


def add_task(title):
    """Add a new task."""
    title = validate_task_title(title)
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


def search_tasks(query):
    """Find tasks whose titles contain the search query."""
    query = validate_search_query(query)
    tasks = load_tasks()
    normalized_query = query.casefold()

    return [
        task for task in tasks
        if normalized_query in task["title"].casefold()
    ]


def get_task_stats():
    """Return total, completed, and pending task counts."""
    tasks = load_tasks()

    total = len(tasks)
    completed = sum(task["completed"] for task in tasks)
    pending = total - completed

    return {
        "total": total,
        "completed": completed,
        "pending": pending
    }


def complete_task(task_id):
    """Mark a task as completed."""
    validate_task_id(task_id)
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
    validate_task_id(task_id)
    tasks = load_tasks()

    updated_tasks = [
        task for task in tasks
        if task["id"] != task_id
    ]

    if len(updated_tasks) == len(tasks):
        raise ValueError(f"Task #{task_id} does not exist.")

    save_tasks(updated_tasks)
