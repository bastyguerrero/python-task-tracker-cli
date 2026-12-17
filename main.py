"""Command-line interface for the Python Task Tracker."""

import argparse
from typing import Any, Sequence

from task_manager import (
    add_task,
    complete_task,
    delete_task,
    get_task_stats,
    get_tasks,
    search_tasks,
)


def display_tasks(
    tasks: list[dict[str, Any]],
    heading: str = "TASK TRACKER",
) -> None:
    """Display tasks in a formatted terminal table."""
    print(f"\n========== {heading} ==========")

    if not tasks:
        print("No tasks found.")
        return

    print(f'{"ID":<6} {"STATUS":<10} TITLE')
    print("-" * 50)

    for task in tasks:
        status = "DONE" if task["completed"] else "PENDING"

        print(
            f'{task["id"]:<6} '
            f'{status:<10} '
            f'{task["title"]}'
        )

    print("-" * 50)
    print(f"Tasks displayed: {len(tasks)}")


def display_stats() -> None:
    """Display task statistics."""
    stats = get_task_stats()

    print("\n========== TASK STATISTICS ==========")
    print(f'Total tasks: {stats["total"]}')
    print(f'Completed: {stats["completed"]}')
    print(f'Pending: {stats["pending"]}')
    print("=====================================")


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Manage personal tasks from your terminal."
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    # Add command
    add_parser = commands.add_parser(
        "add",
        help="Add a new task.",
    )

    add_parser.add_argument(
        "title",
        help="Title of the task.",
    )

    # List command
    commands.add_parser(
        "list",
        help="Display all tasks.",
    )

    # Complete command
    complete_parser = commands.add_parser(
        "complete",
        help="Mark a task as completed.",
    )

    complete_parser.add_argument(
        "id",
        type=int,
        help="Task ID.",
    )

    # Delete command
    delete_parser = commands.add_parser(
        "delete",
        help="Delete a task.",
    )

    delete_parser.add_argument(
        "id",
        type=int,
        help="Task ID.",
    )

    # Search command
    search_parser = commands.add_parser(
        "search",
        help="Search task titles.",
    )

    search_parser.add_argument(
        "query",
        help="Text to search for.",
    )

    # Statistics command
    commands.add_parser(
        "stats",
        help="Display task statistics.",
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Execute the requested CLI command."""
    parser = create_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "add":
            task = add_task(args.title)

            print(
                f'Task added successfully: #{task["id"]}'
            )

        elif args.command == "list":
            display_tasks(get_tasks())

        elif args.command == "complete":
            changed = complete_task(args.id)

            message = (
                "completed!"
                if changed
                else "is already completed."
            )

            print(f"Task #{args.id} {message}")

        elif args.command == "delete":
            delete_task(args.id)

            print(
                f"Task #{args.id} deleted successfully."
            )

        elif args.command == "search":
            display_tasks(
                search_tasks(args.query),
                heading="SEARCH RESULTS",
            )

        elif args.command == "stats":
            display_stats()

    except (ValueError, RuntimeError) as error:
        parser.exit(
            1,
            f"Error: {error}\n",
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())