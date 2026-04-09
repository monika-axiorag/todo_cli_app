import json
import os
import uuid

from utils.logger import setup_logger
from todo_app.config import TASKS_FILE

logger = setup_logger()


def load_tasks():
    """Load tasks from JSON file"""

    if not os.path.exists(TASKS_FILE):
        logger.warning("Tasks file not found. Returning empty list.")
        return []

    try:
        with open(TASKS_FILE, "r") as f:
            tasks = json.load(f)

        logger.info("Tasks loaded successfully")
        return tasks

    except json.JSONDecodeError:
        logger.error("Error decoding tasks file")
        return []


def save_tasks(tasks):
    """Save tasks to JSON file"""

    try:
        with open(TASKS_FILE, "w") as f:
            json.dump(tasks, f, indent=4)

        logger.info("Tasks saved successfully")

    except Exception as e:
        logger.error(f"Error saving tasks: {e}")
        raise RuntimeError(f"Error saving tasks: {e}")


def add_task(title):
    """Add a single task"""

    try:
        tasks = load_tasks()

        new_task = {
            "id": str(uuid.uuid4()),
            "title": title,
            "completed": False
        }

        tasks.append(new_task)
        save_tasks(tasks)

        logger.info(f"Task added: {title}")

    except Exception as e:
        logger.error(f"Error adding task: {e}")


def add_multiple_tasks(task_input):
    """Add multiple tasks separated by comma"""

    tasks = task_input.split(",")

    for task in tasks:
        add_task(task.strip())

    logger.info("Multiple tasks added")


def list_tasks():
    """Display all tasks"""

    tasks = load_tasks()

    logger.info("Listing all tasks")

    if not tasks:
        logger.warning("No tasks available")
        print("No tasks found.")
        return

    for i, task in enumerate(tasks, 1):
        status = "✔" if task["completed"] else "✘"
        print(f"{i}. [{status}] {task['title']}")


def complete_task(index):
    """Mark task as completed"""

    tasks = load_tasks()

    try:
        if 0 <= index < len(tasks):
            tasks[index]["completed"] = True
            save_tasks(tasks)

            logger.info(f"Task completed: {tasks[index]['title']}")
        else:
            logger.warning("Invalid task index for completion")

    except Exception as e:
        logger.error(f"Error completing task: {e}")


def delete_task(index):
    """Delete a task"""

    tasks = load_tasks()

    try:
        if 0 <= index < len(tasks):
            removed = tasks.pop(index)
            save_tasks(tasks)

            logger.info(f"Task deleted: {removed['title']}")
        else:
            logger.warning("Invalid task index for deletion")

    except Exception as e:
        logger.error(f"Error deleting task: {e}")