
import argparse

from task_manager import (
    add_task,
    get_tasks,
    complete_task,
    delete_task
)


def display_tasks():
    """Display all tasks."""

    tasks = get_tasks()

    if not tasks:
        print("\nNo tasks found. Add your first task!")
        return

    print("\n========== TASK TRACKER ==========")

    for task in tasks:
        status = "DONE" if task["completed"] else "PENDING"

        print(
            f'[{status}] #{task["id"]} - {task["title"]}'
        )

    print("==================================")


def create_parser():
    """Configure available CLI commands."""

    parser = argparse.ArgumentParser(
        description="A simple Python Task Tracker CLI."
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Add command
    add_parser = subparsers.add_parser(
        "add",
        help="Add a new task."
    )
    add_parser.add_argument(
        "title",
        help="Title of the task."
    )

    # List command
    subparsers.add_parser(
        "list",
        help="Display all tasks."
    )

    # Complete command
    complete_parser = subparsers.add_parser(
        "complete",
        help="Mark a task as completed."
    )
    complete_parser.add_argument(
        "id",
        type=int,
        help="ID of the task."
    )

    # Delete command
    delete_parser = subparsers.add_parser(
        "delete",
        help="Delete a task."
    )
    delete_parser.add_argument(
        "id",
        type=int,
        help="ID of the task."
    )

    return parser


def main():
    parser = create_parser()
    args = parser.parse_args()

    try:
        if args.command == "add":
            task = add_task(args.title)
            print(
                f'Task added successfully: #{task["id"]}'
            )

        elif args.command == "list":
            display_tasks()

        elif args.command == "complete":
            changed = complete_task(args.id)

            if changed:
                print(f"Task #{args.id} completed!")
            else:
                print(f"Task #{args.id} is already completed.")

        elif args.command == "delete":
            delete_task(args.id)
            print(f"Task #{args.id} deleted successfully.")

    except (ValueError, RuntimeError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
