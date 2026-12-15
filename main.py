import argparse

from task_manager import (
    add_task,
    complete_task,
    delete_task,
    get_task_stats,
    get_tasks,
    search_tasks,
)


def display_tasks(tasks, heading="TASK TRACKER"):
    """Display tasks in a readable table."""
    if not tasks:
        print("\nNo tasks found.")
        return

    print(f"\n========== {heading} ==========")
    print(f'{"ID":<6} {"STATUS":<10} TITLE')
    print("-" * 50)

    for task in tasks:
        status = "DONE" if task["completed"] else "PENDING"
        print(f'{task["id"]:<6} {status:<10} {task["title"]}')

    print("-" * 50)
    print(f"Tasks displayed: {len(tasks)}")


def display_stats():
    """Display task statistics."""
    stats = get_task_stats()

    print("\n========== TASK STATISTICS ==========")
    print(f'Total tasks:     {stats["total"]}')
    print(f'Completed:       {stats["completed"]}')
    print(f'Pending:         {stats["pending"]}')
    print("=====================================")


def create_parser():
    """Configure available CLI commands."""
    parser = argparse.ArgumentParser(
        description="A simple Python Task Tracker CLI."
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    add_parser = subparsers.add_parser(
        "add",
        help="Add a new task."
    )
    add_parser.add_argument(
        "title",
        help="Title of the task."
    )

    subparsers.add_parser(
        "list",
        help="Display all tasks."
    )

    complete_parser = subparsers.add_parser(
        "complete",
        help="Mark a task as completed."
    )
    complete_parser.add_argument(
        "id",
        type=int,
        help="ID of the task."
    )

    delete_parser = subparsers.add_parser(
        "delete",
        help="Delete a task."
    )
    delete_parser.add_argument(
        "id",
        type=int,
        help="ID of the task."
    )

    search_parser = subparsers.add_parser(
        "search",
        help="Search tasks by title."
    )
    search_parser.add_argument(
        "query",
        help="Text to search for in task titles."
    )

    subparsers.add_parser(
        "stats",
        help="Display task statistics."
    )

    return parser


def main():
    parser = create_parser()
    args = parser.parse_args()

    try:
        if args.command == "add":
            task = add_task(args.title)
            print(f'Task added successfully: #{task["id"]}')

        elif args.command == "list":
            display_tasks(get_tasks())

        elif args.command == "complete":
            changed = complete_task(args.id)

            if changed:
                print(f"Task #{args.id} completed!")
            else:
                print(f"Task #{args.id} is already completed.")

        elif args.command == "delete":
            delete_task(args.id)
            print(f"Task #{args.id} deleted successfully.")

        elif args.command == "search":
            matching_tasks = search_tasks(args.query)
            display_tasks(matching_tasks, heading="SEARCH RESULTS")

        elif args.command == "stats":
            display_stats()

    except (ValueError, RuntimeError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
