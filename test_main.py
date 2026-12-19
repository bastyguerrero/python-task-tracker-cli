"""Unit tests for the command-line interface in main.py."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import main
import task_manager


class CLITests(unittest.TestCase):
    """Test CLI argument parsing, command output, and error handling."""

    def setUp(self) -> None:
        """Isolate CLI commands against a temporary task file."""
        self.temp_directory = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_directory.name) / "tasks.json"

        self.file_patch = patch.object(
            task_manager,
            "DATA_FILE",
            self.data_file,
        )
        self.file_patch.start()

        self.addCleanup(self.file_patch.stop)
        self.addCleanup(self.temp_directory.cleanup)

    def run_cli(self, *args: str) -> tuple[int, str, str]:
        """Run main() with the given arguments and capture exit code and output."""
        stdout = io.StringIO()
        stderr = io.StringIO()

        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = main.main(list(args))

        return exit_code, stdout.getvalue(), stderr.getvalue()

    def test_add_and_list_commands(self) -> None:
        """Adding tasks and listing them should render a formatted table."""
        code, out, err = self.run_cli("add", "Learn Python")
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Task added successfully: #1", out)

        code, out, err = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("========== TASK TRACKER ==========", out)
        self.assertIn("PENDING", out)
        self.assertIn("Learn Python", out)
        self.assertIn("Tasks displayed: 1", out)

    def test_list_empty_store_shows_empty_message(self) -> None:
        """Listing when no tasks exist should print a helpful message."""
        code, out, err = self.run_cli("list")

        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("No tasks found.", out)

    def test_complete_command_and_idempotency_message(self) -> None:
        """Completing a task twice should report completion then already completed."""
        self.run_cli("add", "Write tests")

        code1, out1, err1 = self.run_cli("complete", "1")
        self.assertEqual(code1, 0)
        self.assertEqual(err1, "")
        self.assertIn("Task #1 completed!", out1)

        code2, out2, err2 = self.run_cli("complete", "1")
        self.assertEqual(code2, 0)
        self.assertEqual(err2, "")
        self.assertIn("Task #1 is already completed.", out2)

    def test_delete_command(self) -> None:
        """Deleting an existing task should succeed and remove it from list."""
        self.run_cli("add", "Temporary task")

        code, out, err = self.run_cli("delete", "1")
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Task #1 deleted successfully.", out)

        _, list_out, _ = self.run_cli("list")
        self.assertIn("No tasks found.", list_out)

    def test_search_command(self) -> None:
        """Searching should display matching tasks under the search heading."""
        self.run_cli("add", "Study Python")
        self.run_cli("add", "Buy groceries")

        code, out, err = self.run_cli("search", "python")
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("========== SEARCH RESULTS ==========", out)
        self.assertIn("Study Python", out)
        self.assertNotIn("Buy groceries", out)
        self.assertIn("Tasks displayed: 1", out)

    def test_stats_command(self) -> None:
        """Stats should display total, completed, and pending counts."""
        self.run_cli("add", "Task one")
        self.run_cli("add", "Task two")
        self.run_cli("complete", "1")

        code, out, err = self.run_cli("stats")
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("========== TASK STATISTICS ==========", out)
        self.assertIn("Total tasks: 2", out)
        self.assertIn("Completed: 1", out)
        self.assertIn("Pending: 1", out)

    def test_validation_error_writes_to_stderr_and_returns_one(self) -> None:
        """Application errors should print to stderr and return exit code 1."""
        code, out, err = self.run_cli("add", "   ")

        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Error: Task title cannot be empty.", err)

    def test_missing_task_error_returns_one(self) -> None:
        """Operating on a nonexistent task ID should return exit code 1."""
        code, out, err = self.run_cli("delete", "99")

        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Error: Task #99 does not exist.", err)

    def test_storage_error_returns_one(self) -> None:
        """Corrupt storage files should report an error to stderr and exit 1."""
        self.data_file.write_text("{corrupt", encoding="utf-8")

        code, out, err = self.run_cli("list")

        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Error: Unable to load tasks:", err)

    def test_invalid_cli_arguments_exit_with_code_two(self) -> None:
        """Argparse usage errors should raise SystemExit(2)."""
        stderr = io.StringIO()
        with redirect_stderr(stderr), self.assertRaises(SystemExit) as context:
            main.main(["complete", "not-an-int"])

        self.assertEqual(context.exception.code, 2)

    def test_display_tasks_expands_id_column_for_large_ids(self) -> None:
        """Table formatting should accommodate IDs wider than 6 digits."""
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            main.display_tasks(
                [{"id": 12345678, "title": "Large ID task", "completed": False}]
            )

        output = stdout.getvalue()
        self.assertIn("12345678 PENDING    Large ID task", output)


if __name__ == "__main__":
    unittest.main()
