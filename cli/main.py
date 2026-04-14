import sys
from app.services import task_service


def main():
    """
    CLI entrypoint.
    """
    command = sys.argv[1]

    if command == "add":
        title = " ".join(sys.argv[2:])
        task = task_service.add_task(title)
        print("Added:", task)

    elif command == "add-multi":
        titles = sys.argv[2:]
        tasks = task_service.add_multiple_tasks(titles)
        print("Added:", tasks)

    elif command == "list":
        tasks = task_service.get_all_tasks()
        for t in tasks:
            print(t)

    elif command == "complete":
        task_id = sys.argv[2]
        task = task_service.complete_task(task_id)
        print("Completed:", task)

    else:
        print("Unknown command")


if __name__ == "__main__":
    main()