"""Core task operations and JSON persistence for the task tracker."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

DATA_FILE = Path(__file__).resolve().parent / "tasks.json"
MAX_TITLE_LENGTH = 120

REQUIRED_TASK_KEYS = {"id", "title", "completed"}


def validate_task_title(title: str) -> str:
    """Validate and normalize a task title."""
    if not isinstance(title, str):
        raise ValueError("Task title must be a string.")

    normalized_title = title.strip()

    if not normalized_title:
        raise ValueError("Task title cannot be empty.")

    if len(normalized_title) > MAX_TITLE_LENGTH:
        raise ValueError(
            f"Task title cannot exceed {MAX_TITLE_LENGTH} characters."
        )

    return normalized_title


def validate_task_id(task_id: int) -> None:
    """Ensure that a task ID is a positive integer."""
    if isinstance(task_id, bool) or not isinstance(task_id, int):
        raise ValueError("Task ID must be an integer.")

    if task_id <= 0:
        raise ValueError("Task ID must be greater than zero.")


def validate_search_query(query: str) -> str:
    """Validate and normalize a search query."""
    if not isinstance(query, str):
        raise ValueError("Search query must be a string.")

    normalized_query = query.strip()

    if not normalized_query:
        raise ValueError("Search query cannot be empty.")

    return normalized_query


def validate_tasks(tasks: Any) -> None:
    """Validate the structure and contents of stored task records."""
    if not isinstance(tasks, list):
        raise ValueError("Task data must be a list.")

    seen_ids: set[int] = set()

    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            raise ValueError(
                f"Task at position {index} must be an object."
            )

        if set(task) != REQUIRED_TASK_KEYS:
            raise ValueError(
                f"Task at position {index} has invalid fields."
            )

        task_id = task["id"]
        validate_task_id(task_id)

        title = validate_task_title(task["title"])

        if title != task["title"]:
            raise ValueError(
                f"Task #{task_id} has an invalid title format."
            )

        if not isinstance(task["completed"], bool):
            raise ValueError(
                f"Task #{task_id} must have a boolean completed value."
            )

        if task_id in seen_ids:
            raise ValueError(f"Duplicate task ID: {task_id}.")

        seen_ids.add(task_id)


def load_tasks() -> list[dict[str, Any]]:
    """Load tasks from the JSON file.

    Returns an empty list if the file does not exist.
    Raises RuntimeError if the file contains invalid data or cannot be read.
    """
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            tasks = json.load(file)

        validate_tasks(tasks)
        return tasks

    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(
            f"Unable to load tasks: {error}"
        ) from error


def save_tasks(tasks: list[dict[str, Any]]) -> None:
    """Validate and atomically save tasks to the JSON file."""
    validate_tasks(tasks)

    temporary_path: Path | None = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=DATA_FILE.parent,
            prefix=f".{DATA_FILE.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temporary_path = Path(file.name)

            json.dump(tasks, file, indent=4)
            file.write("\n")

        # Using the same directory allows an atomic file replacement.
        os.replace(temporary_path, DATA_FILE)

    except OSError as error:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass

        raise RuntimeError(
            f"Unable to save tasks: {error}"
        ) from error


def add_task(title: str) -> dict[str, Any]:
    """Create a new task and save it."""
    normalized_title = validate_task_title(title)
    tasks = load_tasks()

    new_task = {
        "id": max(
            (task["id"] for task in tasks),
            default=0
        ) + 1,
        "title": normalized_title,
        "completed": False,
    }

    tasks.append(new_task)
    save_tasks(tasks)

    return new_task


def get_tasks() -> list[dict[str, Any]]:
    """Return all stored tasks."""
    return load_tasks()


def search_tasks(query: str) -> list[dict[str, Any]]:
    """Find tasks containing the given query, ignoring letter case."""
    normalized_query = validate_search_query(query).casefold()

    return [
        task
        for task in load_tasks()
        if normalized_query in task["title"].casefold()
    ]


def get_task_stats() -> dict[str, int]:
    """Return the total, completed, and pending task counts."""
    tasks = load_tasks()

    total = len(tasks)
    completed = sum(task["completed"] for task in tasks)

    return {
        "total": total,
        "completed": completed,
        "pending": total - completed,
    }


def complete_task(task_id: int) -> bool:
    """Mark a task as completed.

    Returns False if the task was already completed.
    Raises ValueError if the task does not exist.
    """
    validate_task_id(task_id)
    tasks = load_tasks()

    for task in tasks:
        if task["id"] != task_id:
            continue

        if task["completed"]:
            return False

        task["completed"] = True
        save_tasks(tasks)

        return True

    raise ValueError(f"Task #{task_id} does not exist.")


def delete_task(task_id: int) -> None:
    """Delete a task using its ID."""
    validate_task_id(task_id)

    tasks = load_tasks()

    remaining_tasks = [
        task
        for task in tasks
        if task["id"] != task_id
    ]

    if len(remaining_tasks) == len(tasks):
        raise ValueError(f"Task #{task_id} does not exist.")

    save_tasks(remaining_tasks)