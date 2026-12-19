"""Command-line interface for the Python Task Tracker."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from typing import Final

from task_manager import (
    Task,
    TaskStats,
    add_task,
    complete_task,
    delete_task,
    get_task_stats,
    get_tasks,
    search_tasks,
)

MIN_ID_COLUMN_WIDTH: Final[int] = 6
STATUS_COLUMN_WIDTH: Final[int] = 10
TABLE_DIVIDER_WIDTH: Final[int] = 50


def display_tasks(
    tasks: Sequence[Task],
    heading: str = "TASK TRACKER",
) -> None:
    """Display tasks in a formatted terminal table."""
    print(f"\n========== {heading} ==========")

    if not tasks:
        print("No tasks found.")
        return

    id_width = max(
        MIN_ID_COLUMN_WIDTH,
        max(len(str(task["id"])) for task in tasks),
    )

    print(f"{'ID':<{id_width}} {'STATUS':<{STATUS_COLUMN_WIDTH}} TITLE")
    print("-" * TABLE_DIVIDER_WIDTH)

    for task in tasks:
        status = "DONE" if task["completed"] else "PENDING"
        print(
            f"{task['id']:<{id_width}} {status:<{STATUS_COLUMN_WIDTH}} {task['title']}"
        )

    print("-" * TABLE_DIVIDER_WIDTH)
    print(f"Tasks displayed: {len(tasks)}")


def display_stats(stats: TaskStats) -> None:
    """Display task statistics in a formatted summary block."""
    print("\n========== TASK STATISTICS ==========")
    print(f"Total tasks: {stats['total']}")
    print(f"Completed: {stats['completed']}")
    print(f"Pending: {stats['pending']}")
    print("=====================================")


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Manage personal tasks from your terminal.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add_parser = commands.add_parser("add", help="Add a new task.")
    add_parser.add_argument("title", help="Title of the task.")

    commands.add_parser("list", help="Display all tasks.")

    complete_parser = commands.add_parser(
        "complete",
        help="Mark a task as completed.",
    )
    complete_parser.add_argument("id", type=int, help="Task ID.")

    delete_parser = commands.add_parser("delete", help="Delete a task.")
    delete_parser.add_argument("id", type=int, help="Task ID.")

    search_parser = commands.add_parser("search", help="Search task titles.")
    search_parser.add_argument("query", help="Text to search for.")

    commands.add_parser("stats", help="Display task statistics.")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Execute the requested CLI command and return a process exit code."""
    parser = create_parser()
    args = parser.parse_args(argv)

    try:
        match args.command:
            case "add":
                task = add_task(args.title)
                print(f"Task added successfully: #{task['id']}")
            case "list":
                display_tasks(get_tasks())
            case "complete":
                changed = complete_task(args.id)
                message = "completed!" if changed else "is already completed."
                print(f"Task #{args.id} {message}")
            case "delete":
                delete_task(args.id)
                print(f"Task #{args.id} deleted successfully.")
            case "search":
                display_tasks(
                    search_tasks(args.query),
                    heading="SEARCH RESULTS",
                )
            case "stats":
                display_stats(get_task_stats())
    except (TypeError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
