import uuid
from typing import List, Optional, Dict

from app.storage.file_store import load_tasks, save_tasks
from app.utils.logger import logger

def generate_id(tasks):
    if not tasks:
        return 1
    return max(int(task["id"]) for task in tasks) + 1

def add_task(title: str) -> Dict:
    """
    Add a single task.

    Args:
        title (str): Title of the task.

    Returns:
        Dict: Created task.

    Raises:
        Exception: If task creation fails.
    """
    try:
        logger.info(f"SERVICE: Adding task | title='{title}'")

        tasks = load_tasks()
        new_id = generate_id(tasks)
        new_task = {
            "id": str(new_id),
            "title": title,
            "completed": False
        }

        tasks.append(new_task)
        save_tasks(tasks)

        logger.info(f"SERVICE: Task created | id={new_task['id']}")
        return new_task

    except Exception as e:
        logger.error(f"SERVICE: Failed to add task | error={str(e)}")
        raise


def add_multiple_tasks(titles: List[str]) -> List[Dict]:
    """
    Add multiple tasks efficiently.

    Args:
        titles (List[str]): List of task titles.

    Returns:
        List[Dict]: List of created tasks.

    Raises:
        Exception: If bulk creation fails.
    """
    try:
        logger.info(f"SERVICE: Adding multiple tasks | count={len(titles)}")

        tasks = load_tasks()
        new_tasks = []
        new_id = generate_id(tasks) 
        for title in titles:
            task = {
                "id": str(new_id),
                "title": title,
                "completed": False
            }
            tasks.append(task)
            new_tasks.append(task)

        save_tasks(tasks)

        logger.info(f"SERVICE: Bulk tasks created | count={len(new_tasks)}")
        return new_tasks

    except Exception as e:
        logger.error(f"SERVICE: Failed to add multiple tasks | error={str(e)}")
        raise


def get_all_tasks() -> List[Dict]:
    """
    Retrieve all tasks.

    Returns:
        List[Dict]: List of tasks.

    Raises:
        Exception: If retrieval fails.
    """
    try:
        logger.info("SERVICE: Fetching all tasks")

        tasks = load_tasks()

        logger.info(f"SERVICE: Retrieved tasks | count={len(tasks)}")
        return tasks

    except Exception as e:
        logger.error(f"SERVICE: Failed to fetch tasks | error={str(e)}")
        raise


def complete_task(task_id: str) -> Optional[Dict]:
    """
    Mark a task as completed.

    Args:
        task_id (str): Task ID.

    Returns:
        Optional[Dict]: Updated task if found, else None.

    Raises:
        Exception: If update fails.
    """
    try:
        logger.info(f"SERVICE: Completing task | id={task_id}")

        tasks = load_tasks()

        for task in tasks:
            if task["id"] == task_id:
                task["completed"] = True
                save_tasks(tasks)

                logger.info(f"SERVICE: Task completed | id={task_id}")
                return task

        logger.warning(f"SERVICE: Task not found | id={task_id}")
        return None

    except Exception as e:
        logger.error(f"SERVICE: Failed to complete task | id={task_id} | error={str(e)}")
        raise