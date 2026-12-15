import unittest
from unittest.mock import patch

from task_manager import add_task, complete_task, delete_task, get_tasks


class TestTaskManager(unittest.TestCase):

    def setUp(self):
        self.tasks = []

    @patch("task_manager.load_tasks")
    @patch("task_manager.save_tasks")
    def test_add_task(self, mock_save, mock_load):
        mock_load.return_value = self.tasks

        task = add_task("Learn Python")

        self.assertEqual(task["title"], "Learn Python")
        self.assertFalse(task["completed"])
        mock_save.assert_called_once()

    @patch("task_manager.load_tasks")
    def test_get_tasks(self, mock_load):
        mock_load.return_value = [{"id": 1, "title": "Study", "completed": False}]

        tasks = get_tasks()

        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Study")

    @patch("task_manager.load_tasks")
    @patch("task_manager.save_tasks")
    def test_complete_task(self, mock_save, mock_load):
        mock_load.return_value = [
            {"id": 1, "title": "Study", "completed": False}
        ]

        result = complete_task(1)

        self.assertTrue(result)
        mock_save.assert_called_once()

    @patch("task_manager.load_tasks")
    @patch("task_manager.save_tasks")
    def test_delete_task(self, mock_save, mock_load):
        mock_load.return_value = [
            {"id": 1, "title": "Study", "completed": False}
        ]

        delete_task(1)

        mock_save.assert_called_once_with([])

    def test_add_empty_task(self):
        with self.assertRaises(ValueError):
            add_task("   ")

    def test_add_task_too_long(self):
        with self.assertRaises(ValueError):
            add_task("A" * 121)


if __name__ == "__main__":
    unittest.main()
