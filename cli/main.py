import sys
from app.services import task_service
from app.utils.logger import logger


def print_help():
    """
    Display CLI usage instructions.
    """
    help_text = """
Usage:
    todocli add "task title"
    todocli add-multi "task1" "task2"
    todocli list
    todocli complete <task_id>
"""
    print(help_text)


def main():
    """
    CLI entrypoint for Todo application.

    Handles command-line arguments and routes commands
    to appropriate service functions.

    Raises:
        SystemExit: For invalid usage.
    """
    try:
        if len(sys.argv) < 2:
            logger.warning("CLI: No command provided")
            print_help()
            return

        command = sys.argv[1]

        logger.info(f"CLI: Command received | command={command}")

        # ---------------- ADD ----------------
        if command == "add":
            if len(sys.argv) < 3:
                logger.warning("CLI: Missing task title for add")
                print("Error: Task title required")
                return

            title = " ".join(sys.argv[2:])
            task = task_service.add_task(1, title)  # Assuming user_id=1 for CLI

            print(f"✅ Task added: {task['id']} | {task['title']}")

        # ---------------- ADD MULTI ----------------
        elif command == "add-multi":
            if len(sys.argv) < 3:
                logger.warning("CLI: Missing titles for add-multi")
                print("Error: At least one task title required")
                return

            titles = sys.argv[2:]
            tasks = [{"title": title, "description": None} for title in titles]
            tasks = task_service.add_multiple_tasks(1, tasks)  # Assuming user_id=1 for CLI

            print(f"✅ {len(tasks)} tasks added")
            for t in tasks:
                print(f"- {t['id']} | {t['title']}")

        # ---------------- LIST ----------------
        elif command == "list":
            tasks = task_service.get_user_tasks_service(1)

            if not tasks:
                print("📭 No tasks found")
                return

            print("📋 Tasks:")
            for t in tasks:
                status = "✅" if t["completed"] else "❌"
                print(f"{status} {t['id']} | {t['title']}")

        # ---------------- COMPLETE ----------------
        elif command == "complete":
            if len(sys.argv) < 3:
                logger.warning("CLI: Missing task_id for complete")
                print("Error: Task ID required")
                return

            task_id = int(sys.argv[2])
            task = task_service.complete_task(1, task_id)

            if not task:
                logger.warning(f"CLI: Task not found | id={task_id}")
                print("❌ Task not found")
                return

            print(f"✅ Task completed: {task['id']}")

        # ---------------- UNKNOWN ----------------
        else:
            logger.warning(f"CLI: Unknown command | command={command}")
            print("❌ Unknown command")
            print_help()

    except Exception as e:
        logger.error(f"CLI: Unexpected error | error={str(e)}")
        print("❌ Something went wrong. Check logs for details.")


if __name__ == "__main__":
    main()