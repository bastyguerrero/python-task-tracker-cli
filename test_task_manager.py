"""Unit tests for task validation, persistence, and CRUD operations."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

import task_manager
from task_manager import (
    MAX_TITLE_LENGTH,
    Task,
    add_task,
    complete_task,
    delete_task,
    get_task_stats,
    get_tasks,
    load_tasks,
    save_tasks,
    search_tasks,
    validate_search_query,
    validate_task_id,
    validate_task_title,
    validate_tasks,
)


class TaskManagerTests(unittest.TestCase):
    """Test the task manager's core functionality."""

    def setUp(self) -> None:
        """Create an isolated temporary task database for each test."""
        self.tasks: list[Task] = [
            {
                "id": 1,
                "title": "Study Python",
                "completed": False,
            },
            {
                "id": 2,
                "title": "Read a book",
                "completed": True,
            },
        ]

        self.temp_directory = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_directory.name) / "tasks.json"
        self.data_file.write_text(json.dumps(self.tasks), encoding="utf-8")

        self.file_patch = patch.object(
            task_manager,
            "DATA_FILE",
            self.data_file,
        )
        self.file_patch.start()

        self.addCleanup(self.file_patch.stop)
        self.addCleanup(self.temp_directory.cleanup)

    def test_title_is_trimmed_and_allows_max_length(self) -> None:
        """Whitespace around titles should be removed and max length accepted."""
        self.assertEqual(validate_task_title("  Learn Python  "), "Learn Python")

        exact_limit = "x" * MAX_TITLE_LENGTH
        self.assertEqual(validate_task_title(exact_limit), exact_limit)

    def test_rejects_invalid_title_values(self) -> None:
        """Empty, oversized, or control-character titles should raise ValueError."""
        invalid_titles = (
            "",
            "   ",
            "x" * (MAX_TITLE_LENGTH + 1),
            "Line 1\nLine 2",
            "Tab\there",
            "Carriage\rreturn",
        )

        for title in invalid_titles:
            with self.subTest(title=title), self.assertRaises(ValueError):
                validate_task_title(title)

    def test_rejects_non_string_title(self) -> None:
        """Non-string titles should raise TypeError."""
        for title in cast(tuple[Any, ...], (123, None, ["task"])):
            with self.subTest(title=title), self.assertRaises(TypeError):
                validate_task_title(title)

    def test_validate_task_id_returns_positive_integer(self) -> None:
        """Positive integer IDs should be accepted and returned."""
        self.assertEqual(validate_task_id(1), 1)
        self.assertEqual(validate_task_id(42), 42)

    def test_rejects_non_positive_ids(self) -> None:
        """Zero and negative task IDs should raise ValueError."""
        for task_id in (0, -1, -100):
            with self.subTest(task_id=task_id), self.assertRaises(ValueError):
                validate_task_id(task_id)

    def test_rejects_non_integer_ids_including_boolean(self) -> None:
        """Non-integer and boolean IDs should raise TypeError."""
        for task_id in cast(tuple[Any, ...], (True, False, "1", 1.5, None)):
            with self.subTest(task_id=task_id), self.assertRaises(TypeError):
                validate_task_id(task_id)

    def test_validate_search_query(self) -> None:
        """Search queries should be trimmed and reject blank or non-string values."""
        self.assertEqual(validate_search_query("  python  "), "python")

        for blank_query in ("", "   "):
            with self.subTest(query=blank_query), self.assertRaises(ValueError):
                validate_search_query(blank_query)

        with self.assertRaises(TypeError):
            validate_search_query(cast(Any, 123))

    def test_rejects_malformed_and_duplicate_records(self) -> None:
        """Stored tasks must have valid structure, types, fields, and unique IDs."""
        type_error_payloads: tuple[object, ...] = (
            {"not": "a list"},
            ["not a dict"],
            [{"id": 1, "title": "Invalid status", "completed": "no"}],
            [{"id": True, "title": "Bool ID", "completed": False}],
        )

        for payload in type_error_payloads:
            with self.subTest(payload=payload), self.assertRaises(TypeError):
                validate_tasks(payload)

        value_error_payloads: tuple[object, ...] = (
            [{"id": 1, "title": "Missing completed"}],
            [{"id": 1, "title": "Extra", "completed": False, "priority": 1}],
            [{"id": 1, "title": "  Untrimmed  ", "completed": False}],
            [{"id": 0, "title": "Zero ID", "completed": False}],
            [self.tasks[0], {"id": 1, "title": "Duplicate", "completed": False}],
        )

        for payload in value_error_payloads:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                validate_tasks(payload)

    def test_add_task_uses_next_id_and_normalizes_title(self) -> None:
        """New tasks should receive the next ID and a trimmed title."""
        task = add_task("  Build a CLI  ")

        expected_task: Task = {
            "id": 3,
            "title": "Build a CLI",
            "completed": False,
        }

        self.assertEqual(task, expected_task)
        self.assertEqual(load_tasks()[-1], task)

    def test_add_task_to_empty_store_starts_at_one(self) -> None:
        """The first task added to an empty store should receive ID 1."""
        self.data_file.unlink()

        task = add_task("First task")

        self.assertEqual(
            task,
            {"id": 1, "title": "First task", "completed": False},
        )

    def test_get_tasks_returns_all_stored_tasks(self) -> None:
        """get_tasks should return every persisted task record."""
        self.assertEqual(get_tasks(), self.tasks)

    def test_complete_task_is_idempotent(self) -> None:
        """Completing a task twice should only persist on the first call."""
        first_result = complete_task(1)
        second_result = complete_task(1)

        self.assertTrue(first_result)
        self.assertFalse(second_result)
        self.assertTrue(load_tasks()[0]["completed"])

    def test_complete_missing_task_raises(self) -> None:
        """Completing a nonexistent task should raise ValueError."""
        with self.assertRaisesRegex(ValueError, "does not exist"):
            complete_task(99)

    def test_delete_task_and_missing_task(self) -> None:
        """Deleting a task should remove it from storage."""
        delete_task(1)

        remaining_ids = [task["id"] for task in load_tasks()]
        self.assertEqual(remaining_ids, [2])

        with self.assertRaisesRegex(ValueError, "does not exist"):
            delete_task(1)

    def test_search_is_case_insensitive_and_trimmed(self) -> None:
        """Searching should ignore letter case and surrounding whitespace."""
        results = search_tasks("  PYTHON  ")

        self.assertEqual([task["id"] for task in results], [1])
        self.assertEqual(search_tasks("nonexistent"), [])

    def test_search_rejects_blank_query(self) -> None:
        """A search query cannot contain only whitespace."""
        with self.assertRaises(ValueError):
            search_tasks("   ")

    def test_statistics_for_mixed_tasks(self) -> None:
        """Statistics should correctly count completed and pending tasks."""
        self.assertEqual(
            get_task_stats(),
            {"total": 2, "completed": 1, "pending": 1},
        )

    def test_statistics_for_empty_store(self) -> None:
        """An empty task list should return zero counts."""
        save_tasks([])

        self.assertEqual(
            get_task_stats(),
            {"total": 0, "completed": 0, "pending": 0},
        )

    def test_load_missing_file_returns_empty_list(self) -> None:
        """A missing JSON file should represent an empty task list."""
        self.data_file.unlink()

        self.assertEqual(load_tasks(), [])

    def test_load_invalid_json_raises_contextual_error(self) -> None:
        """Malformed JSON should produce a readable RuntimeError."""
        self.data_file.write_text("{invalid", encoding="utf-8")

        with self.assertRaisesRegex(RuntimeError, "Unable to load tasks"):
            load_tasks()

    def test_load_invalid_schema_raises_contextual_error(self) -> None:
        """Structurally invalid JSON data should raise RuntimeError."""
        self.data_file.write_text(
            json.dumps([{"id": 1, "title": "Bad", "completed": "yes"}]),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(RuntimeError, "Unable to load tasks"):
            load_tasks()

    def test_save_rejects_invalid_records(self) -> None:
        """Invalid task records must not be saved."""
        invalid_tasks = cast(
            list[Task],
            [{"id": 1, "title": "Bad", "completed": "false"}],
        )

        with self.assertRaises(TypeError):
            save_tasks(invalid_tasks)

    def test_save_and_load_round_trip(self) -> None:
        """Saved tasks should be identical when loaded again."""
        save_tasks(self.tasks)

        self.assertEqual(load_tasks(), self.tasks)

    def test_save_creates_parent_directory_and_supports_explicit_path(self) -> None:
        """Functions should accept an explicit data_file path and create parents."""
        nested_file = Path(self.temp_directory.name) / "nested" / "dir" / "tasks.json"

        created = add_task("Isolated task", data_file=nested_file)

        self.assertEqual(created["id"], 1)
        self.assertEqual(get_tasks(data_file=nested_file), [created])
        # Default data file must remain unaffected.
        self.assertEqual(len(get_tasks()), 2)

    def test_save_cleans_up_temp_file_on_replace_failure(self) -> None:
        """A failed atomic replace should clean up temp files and preserve data."""
        with (
            patch(
                "task_manager.os.replace",
                side_effect=OSError("disk full"),
            ),
            self.assertRaisesRegex(RuntimeError, "Unable to save tasks"),
        ):
            save_tasks(self.tasks)

        temp_files = list(Path(self.temp_directory.name).glob(".*.tmp"))
        self.assertEqual(temp_files, [])
        self.assertEqual(load_tasks(), self.tasks)


if __name__ == "__main__":
    unittest.main()
