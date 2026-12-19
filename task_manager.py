"""Core task operations and JSON persistence for the task tracker."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Final, TypedDict

__all__ = [
    "DATA_FILE",
    "MAX_TITLE_LENGTH",
    "REQUIRED_TASK_KEYS",
    "Task",
    "TaskStats",
    "add_task",
    "complete_task",
    "delete_task",
    "get_task_stats",
    "get_tasks",
    "load_tasks",
    "save_tasks",
    "search_tasks",
    "validate_search_query",
    "validate_task_id",
    "validate_task_title",
    "validate_tasks",
]

DATA_FILE: Path = Path(__file__).resolve().parent / "tasks.json"
MAX_TITLE_LENGTH: Final[int] = 120
REQUIRED_TASK_KEYS: Final[frozenset[str]] = frozenset({"id", "title", "completed"})


class Task(TypedDict):
    """Serialized representation of a single task record."""

    id: int
    title: str
    completed: bool


class TaskStats(TypedDict):
    """Summary counts of stored tasks."""

    total: int
    completed: int
    pending: int


def _resolve_data_file(data_file: Path | None) -> Path:
    """Return the explicit data file path or the module default."""
    return DATA_FILE if data_file is None else data_file


def _cleanup_temp_file(path: Path | None) -> None:
    """Best-effort removal of a temporary file after a failed write."""
    if path is None:
        return

    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass


def validate_task_title(title: str) -> str:
    """Validate and normalize a task title.

    Args:
        title: Raw task title provided by the caller.

    Returns:
        The trimmed task title.

    Raises:
        TypeError: If ``title`` is not a string.
        ValueError: If ``title`` is empty, contains control characters, or
            exceeds ``MAX_TITLE_LENGTH`` characters.
    """
    if not isinstance(title, str):
        raise TypeError("Task title must be a string.")

    normalized_title = title.strip()

    if not normalized_title:
        raise ValueError("Task title cannot be empty.")

    if not normalized_title.isprintable():
        raise ValueError("Task title cannot contain control characters.")

    if len(normalized_title) > MAX_TITLE_LENGTH:
        raise ValueError(f"Task title cannot exceed {MAX_TITLE_LENGTH} characters.")

    return normalized_title


def validate_task_id(task_id: int) -> int:
    """Ensure that a task ID is a positive integer.

    Args:
        task_id: Identifier to validate.

    Returns:
        The validated task ID.

    Raises:
        TypeError: If ``task_id`` is a boolean or not an integer.
        ValueError: If ``task_id`` is less than or equal to zero.
    """
    if isinstance(task_id, bool) or not isinstance(task_id, int):
        raise TypeError("Task ID must be an integer.")

    if task_id <= 0:
        raise ValueError("Task ID must be greater than zero.")

    return task_id


def validate_search_query(query: str) -> str:
    """Validate and normalize a search query.

    Args:
        query: Raw search string provided by the caller.

    Returns:
        The trimmed search query.

    Raises:
        TypeError: If ``query`` is not a string.
        ValueError: If ``query`` is empty or whitespace-only.
    """
    if not isinstance(query, str):
        raise TypeError("Search query must be a string.")

    normalized_query = query.strip()

    if not normalized_query:
        raise ValueError("Search query cannot be empty.")

    return normalized_query


def validate_tasks(tasks: object) -> list[Task]:
    """Validate the structure and contents of stored task records.

    Args:
        tasks: Deserialized JSON payload expected to be a list of task objects.

    Returns:
        A validated list of ``Task`` dictionaries.

    Raises:
        TypeError: If ``tasks`` is not a list, an item is not a dictionary, or
            a field has an invalid type.
        ValueError: If a task has unexpected/missing fields, an invalid value,
            an untrimmed title, or a duplicate ID.
    """
    if not isinstance(tasks, list):
        raise TypeError("Task data must be a list.")

    validated_tasks: list[Task] = []
    seen_ids: set[int] = set()

    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            raise TypeError(f"Task at position {index} must be an object.")

        if set(task) != REQUIRED_TASK_KEYS:
            raise ValueError(f"Task at position {index} has invalid fields.")

        task_id = validate_task_id(task["id"])
        raw_title = task["title"]
        title = validate_task_title(raw_title)

        if title != raw_title:
            raise ValueError(f"Task #{task_id} has an invalid title format.")

        completed = task["completed"]
        if not isinstance(completed, bool):
            raise TypeError(f"Task #{task_id} must have a boolean completed value.")

        if task_id in seen_ids:
            raise ValueError(f"Duplicate task ID: {task_id}.")

        seen_ids.add(task_id)
        validated_tasks.append(
            {
                "id": task_id,
                "title": title,
                "completed": completed,
            }
        )

    return validated_tasks


def load_tasks(data_file: Path | None = None) -> list[Task]:
    """Load tasks from the JSON file.

    Returns an empty list if the file does not exist.
    Raises RuntimeError if the file contains invalid data or cannot be read.
    """
    target_file = _resolve_data_file(data_file)

    if not target_file.exists():
        return []

    try:
        with target_file.open("r", encoding="utf-8") as file:
            raw_tasks: object = json.load(file)

        return validate_tasks(raw_tasks)

    except (OSError, json.JSONDecodeError, TypeError, ValueError) as error:
        raise RuntimeError(f"Unable to load tasks: {error}") from error


def save_tasks(tasks: list[Task], data_file: Path | None = None) -> None:
    """Validate and atomically save tasks to the JSON file."""
    validated_tasks = validate_tasks(tasks)
    target_file = _resolve_data_file(data_file)
    temporary_path: Path | None = None

    try:
        target_file.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target_file.parent,
            prefix=f".{target_file.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temporary_path = Path(file.name)
            json.dump(validated_tasks, file, indent=4)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())

        # Using the same directory allows an atomic file replacement.
        os.replace(temporary_path, target_file)

    except OSError as error:
        _cleanup_temp_file(temporary_path)
        raise RuntimeError(f"Unable to save tasks: {error}") from error
    except BaseException:
        _cleanup_temp_file(temporary_path)
        raise


def add_task(title: str, data_file: Path | None = None) -> Task:
    """Create a new task and save it."""
    normalized_title = validate_task_title(title)
    tasks = load_tasks(data_file=data_file)

    new_task: Task = {
        "id": max((task["id"] for task in tasks), default=0) + 1,
        "title": normalized_title,
        "completed": False,
    }

    tasks.append(new_task)
    save_tasks(tasks, data_file=data_file)

    return new_task


def get_tasks(data_file: Path | None = None) -> list[Task]:
    """Return all stored tasks."""
    return load_tasks(data_file=data_file)


def search_tasks(query: str, data_file: Path | None = None) -> list[Task]:
    """Find tasks containing the given query, ignoring letter case."""
    normalized_query = validate_search_query(query).casefold()

    return [
        task
        for task in load_tasks(data_file=data_file)
        if normalized_query in task["title"].casefold()
    ]


def get_task_stats(data_file: Path | None = None) -> TaskStats:
    """Return the total, completed, and pending task counts."""
    tasks = load_tasks(data_file=data_file)

    total = len(tasks)
    completed = sum(1 for task in tasks if task["completed"])

    return {
        "total": total,
        "completed": completed,
        "pending": total - completed,
    }


def complete_task(task_id: int, data_file: Path | None = None) -> bool:
    """Mark a task as completed.

    Returns False if the task was already completed.
    Raises ValueError if the task does not exist.
    """
    validated_id = validate_task_id(task_id)
    tasks = load_tasks(data_file=data_file)

    for task in tasks:
        if task["id"] != validated_id:
            continue

        if task["completed"]:
            return False

        task["completed"] = True
        save_tasks(tasks, data_file=data_file)
        return True

    raise ValueError(f"Task #{validated_id} does not exist.")


def delete_task(task_id: int, data_file: Path | None = None) -> None:
    """Delete a task using its ID."""
    validated_id = validate_task_id(task_id)
    tasks = load_tasks(data_file=data_file)

    remaining_tasks = [task for task in tasks if task["id"] != validated_id]

    if len(remaining_tasks) == len(tasks):
        raise ValueError(f"Task #{validated_id} does not exist.")

    save_tasks(remaining_tasks, data_file=data_file)
