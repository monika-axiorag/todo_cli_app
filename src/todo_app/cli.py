import argparse
from todo_app.task_manager import add_task, list_tasks, complete_task, delete_task


def main():
    parser = argparse.ArgumentParser(description="CLI Todo App")
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser("add")
    add_parser.add_argument("title")

    subparsers.add_parser("list")

    complete_parser = subparsers.add_parser("complete")
    complete_parser.add_argument("index", type=int)

    delete_parser = subparsers.add_parser("delete")
    delete_parser.add_argument("index", type=int)

    args = parser.parse_args()

    if args.command == "add":
        add_task(args.title)
    elif args.command == "list":
        list_tasks()
    elif args.command == "complete":
        complete_task(args.index - 1)
    elif args.command == "delete":
        delete_task(args.index - 1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()