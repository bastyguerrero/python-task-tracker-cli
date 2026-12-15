import json
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from task_manager import (
    add_task,
    complete_task,
    delete_task,
    get_tasks,
    load_tasks,
    save_tasks,
    validate_task_id,
    validate_task_title,
    validate_tasks,
)


class TestTaskManager(unittest.TestCase):

    def setUp(self):
        self.tasks = [
            {"id": 1, "title": "Study Python", "completed": False}
        ]

    # Task creation tests

    @patch("task_manager.save_tasks")
    @patch("task_manager.load_tasks")
    def test_add_task(self, mock_load, mock_save):
        mock_load.return_value = []

        task = add_task("Learn Python")

        self.assertEqual(task["id"], 1)
        self.assertEqual(task["title"], "Learn Python")
        self.assertFalse(task["completed"])
        mock_save.assert_called_once()

    @patch("task_manager.load_tasks")
    def test_get_tasks(self, mock_load):
        mock_load.return_value = self.tasks

        tasks = get_tasks()

        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Study Python")

    def test_add_empty_task(self):
        with self.assertRaises(ValueError):
            validate_task_title("   ")

    def test_add_task_too_long(self):
        with self.assertRaises(ValueError):
            validate_task_title("A" * 121)

    def test_add_non_string_task(self):
        with self.assertRaises(ValueError):
            validate_task_title(123)

    # Task completion tests

    @patch("task_manager.save_tasks")
    @patch("task_manager.load_tasks")
    def test_complete_task(self, mock_load, mock_save):
        mock_load.return_value = self.tasks.copy()

        result = complete_task(1)

        self.assertTrue(result)
        mock_save.assert_called_once()

    @patch("task_manager.save_tasks")
    @patch("task_manager.load_tasks")
    def test_complete_already_completed_task(
        self, mock_load, mock_save
    ):
        mock_load.return_value = [
            {"id": 1, "title": "Study Python", "completed": True}
        ]

        result = complete_task(1)

        self.assertFalse(result)
        mock_save.assert_not_called()

    @patch("task_manager.load_tasks")
    def test_complete_missing_task(self, mock_load):
        mock_load.return_value = []

        with self.assertRaises(ValueError):
            complete_task(99)

    # Task deletion tests

    @patch("task_manager.save_tasks")
    @patch("task_manager.load_tasks")
    def test_delete_task(self, mock_load, mock_save):
        mock_load.return_value = self.tasks.copy()

        delete_task(1)

        mock_save.assert_called_once_with([])

    @patch("task_manager.load_tasks")
    def test_delete_missing_task(self, mock_load):
        mock_load.return_value = []

        with self.assertRaises(ValueError):
            delete_task(99)

    # Task ID validation tests

    def test_reject_zero_task_id(self):
        with self.assertRaises(ValueError):
            validate_task_id(0)

    def test_reject_negative_task_id(self):
        with self.assertRaises(ValueError):
            validate_task_id(-1)

    def test_reject_boolean_task_id(self):
        with self.assertRaises(ValueError):
            validate_task_id(True)

    # Task data validation tests

    def test_reject_duplicate_task_ids(self):
        duplicate_tasks = [
            {"id": 1, "title": "First", "completed": False},
            {"id": 1, "title": "Second", "completed": False},
        ]

        with self.assertRaises(ValueError):
            validate_tasks(duplicate_tasks)

    def test_reject_invalid_task_record(self):
        invalid_tasks = [{"id": 1, "title": "Missing completed"}]

        with self.assertRaises(ValueError):
            validate_tasks(invalid_tasks)

    def test_reject_non_boolean_completion(self):
        invalid_tasks = [
            {"id": 1, "title": "Study", "completed": "yes"}
        ]

        with self.assertRaises(ValueError):
            validate_tasks(invalid_tasks)

    def test_reject_non_list_task_data(self):
        with self.assertRaises(ValueError):
            validate_tasks({"id": 1})

    # File persistence tests

    def test_save_and_load_tasks(self):
        with tempfile.TemporaryDirectory() as directory:
            temporary_file = Path(directory) / "tasks.json"

            with patch("task_manager.DATA_FILE", temporary_file):
                save_tasks(self.tasks)
                loaded_tasks = load_tasks()

            self.assertEqual(loaded_tasks, self.tasks)

    def test_load_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            temporary_file = Path(directory) / "tasks.json"
            temporary_file.write_text("{invalid json", encoding="utf-8")

            with patch("task_manager.DATA_FILE", temporary_file):
                with self.assertRaises(RuntimeError):
                    load_tasks()

    def test_load_duplicate_task_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            temporary_file = Path(directory) / "tasks.json"

            duplicate_tasks = [
                {"id": 1, "title": "First", "completed": False},
                {"id": 1, "title": "Second", "completed": False},
            ]

            temporary_file.write_text(
                json.dumps(duplicate_tasks),
                encoding="utf-8"
            )

            with patch("task_manager.DATA_FILE", temporary_file):
                with self.assertRaises(RuntimeError):
                    load_tasks()

    def test_save_invalid_tasks(self):
        invalid_tasks = [
            {"id": 1, "title": "Study", "completed": "yes"}
        ]

        with self.assertRaises(ValueError):
            save_tasks(invalid_tasks)


if __name__ == "__main__":
    unittest.main()
