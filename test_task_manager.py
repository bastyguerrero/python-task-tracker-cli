"""Unit tests for task validation, persistence, and CRUD operations."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import task_manager

from task_manager import (
    add_task,
    complete_task,
    delete_task,
    get_task_stats,
    load_tasks,
    save_tasks,
    search_tasks,
    validate_task_id,
    validate_task_title,
    validate_tasks,
)


class TaskManagerTests(unittest.TestCase):
    """Test the task manager's core functionality."""

    def setUp(self) -> None:
        """Create an isolated temporary task database for each test."""
        self.tasks = [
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

        self.data_file = (
            Path(self.temp_directory.name) / "tasks.json"
        )

        self.data_file.write_text(
            json.dumps(self.tasks),
            encoding="utf-8",
        )

        self.file_patch = patch.object(
            task_manager,
            "DATA_FILE",
            self.data_file,
        )

        self.file_patch.start()

        self.addCleanup(self.file_patch.stop)
        self.addCleanup(self.temp_directory.cleanup)

    def test_title_is_trimmed(self) -> None:
        """Whitespace around titles should be removed."""
        result = validate_task_title("  Learn Python  ")

        self.assertEqual(result, "Learn Python")

    def test_rejects_invalid_titles(self) -> None:
        """Empty, oversized, and non-string titles should fail."""
        invalid_titles = (
            "",
            "   ",
            "x" * 121,
            123,
        )

        for title in invalid_titles:
            with self.subTest(title=title):
                with self.assertRaises(ValueError):
                    validate_task_title(title)

    def test_rejects_invalid_ids_including_boolean(self) -> None:
        """IDs must be positive integers, not booleans."""
        invalid_ids = (
            0,
            -1,
            True,
            "1",
        )

        for task_id in invalid_ids:
            with self.subTest(task_id=task_id):
                with self.assertRaises(ValueError):
                    validate_task_id(task_id)

    def test_rejects_malformed_and_duplicate_records(self) -> None:
        """Stored tasks must have valid fields and unique IDs."""
        invalid_records = [
            {"id": 1, "title": "Missing completed"},
            {
                "id": 1,
                "title": "Invalid status",
                "completed": "no",
            },
            {
                "id": 1,
                "title": "Duplicate",
                "completed": False,
            },
        ]

        invalid_task_lists = (
            {"not": "a list"},
            [invalid_records[0]],
            [invalid_records[1]],
            [self.tasks[0], invalid_records[2]],
        )

        for records in invalid_task_lists:
            with self.subTest(records=records):
                with self.assertRaises(ValueError):
                    validate_tasks(records)

    def test_add_task_uses_next_id_and_normalizes_title(self) -> None:
        """New tasks should receive the next ID and a trimmed title."""
        task = add_task("  Build a CLI  ")

        expected_task = {
            "id": 3,
            "title": "Build a CLI",
            "completed": False,
        }

        self.assertEqual(task, expected_task)
        self.assertEqual(load_tasks()[-1], task)

    def test_complete_task_is_idempotent(self) -> None:
        """Completing a task twice should not change it twice."""
        first_result = complete_task(1)
        second_result = complete_task(1)

        self.assertTrue(first_result)
        self.assertFalse(second_result)
        self.assertTrue(load_tasks()[0]["completed"])

    def test_complete_missing_task_raises(self) -> None:
        """Completing a nonexistent task should raise ValueError."""
        with self.assertRaisesRegex(
            ValueError,
            "does not exist",
        ):
            complete_task(99)

    def test_delete_task_and_missing_task(self) -> None:
        """Deleting a task should remove it from storage."""
        delete_task(1)

        remaining_ids = [
            task["id"]
            for task in load_tasks()
        ]

        self.assertEqual(remaining_ids, [2])

        with self.assertRaises(ValueError):
            delete_task(1)

    def test_search_is_case_insensitive(self) -> None:
        """Searching should ignore uppercase and lowercase differences."""
        results = search_tasks("PYTHON")

        self.assertEqual(
            [task["id"] for task in results],
            [1],
        )

    def test_search_rejects_blank_query(self) -> None:
        """A search query cannot contain only whitespace."""
        with self.assertRaises(ValueError):
            search_tasks("   ")

    def test_statistics_for_mixed_tasks(self) -> None:
        """Statistics should correctly count completed and pending tasks."""
        expected_stats = {
            "total": 2,
            "completed": 1,
            "pending": 1,
        }

        self.assertEqual(
            get_task_stats(),
            expected_stats,
        )

    def test_statistics_for_empty_store(self) -> None:
        """An empty task list should return zero counts."""
        save_tasks([])

        expected_stats = {
            "total": 0,
            "completed": 0,
            "pending": 0,
        }

        self.assertEqual(
            get_task_stats(),
            expected_stats,
        )

    def test_load_missing_file_returns_empty_list(self) -> None:
        """A missing JSON file should represent an empty task list."""
        self.data_file.unlink()

        self.assertEqual(load_tasks(), [])

    def test_load_invalid_json_raises_contextual_error(self) -> None:
        """Malformed JSON should produce a readable error."""
        self.data_file.write_text(
            "{invalid",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Unable to load tasks",
        ):
            load_tasks()

    def test_save_rejects_invalid_records(self) -> None:
        """Invalid task records must not be saved."""
        invalid_tasks = [
            {
                "id": 1,
                "title": "Bad",
                "completed": "false",
            }
        ]

        with self.assertRaises(ValueError):
            save_tasks(invalid_tasks)

    def test_save_and_load_round_trip(self) -> None:
        """Saved tasks should be identical when loaded again."""
        save_tasks(self.tasks)

        self.assertEqual(
            load_tasks(),
            self.tasks,
        )


if __name__ == "__main__":
    unittest.main()