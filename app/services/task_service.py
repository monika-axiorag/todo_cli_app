from typing import List, Dict,Optional

from app.storage.file_store import (
    add_task_for_user,
    add_multiple_tasks_for_user,
    get_user_tasks,
    complete_user_task,
)
from app.utils.logger import logger


def _convert_user_task(ut_data: Dict, task_data: Dict = None) -> Dict:
    """Convert file storage format to service format."""
    return {
        "id": ut_data["task_id"],
        "title": task_data.get("title") if task_data else "Unknown",
        "description": task_data.get("description") if task_data else None,
        "completed": ut_data["completed"],
        "user_task_id": ut_data["id"],
    }


def add_task(user_id: int, title: str, description: str = None) -> Dict:
    """Add a task for a user."""
    try:
        logger.info(f"SERVICE: Adding task for user | user_id={user_id} | title='{title}'")
        user_task = add_task_for_user(user_id, title, description)
        logger.info(f"SERVICE: Task added | user_id={user_id} | task_id={user_task['task_id']}")
        return user_task

    except Exception as e:
        logger.error(f"SERVICE: Failed to add task | error={str(e)}")
        raise


def add_multiple_tasks(user_id: int, tasks: List[Dict[str, Optional[str]]]) -> List[Dict]:
    """Add multiple tasks for a user."""
    try:
        logger.info(f"SERVICE: Adding multiple tasks for user | user_id={user_id} | count={len(tasks)}")
        user_tasks = add_multiple_tasks_for_user(user_id, tasks)
        logger.info(f"SERVICE: Multiple tasks added | user_id={user_id} | count={len(user_tasks)}")
        return user_tasks

    except Exception as e:
        logger.error(f"SERVICE: Failed to add multiple tasks | error={str(e)}")
        raise


def get_user_tasks_service(user_id: int) -> List[Dict]:
    """Get all tasks for a user."""
    try:
        logger.info(f"SERVICE: Fetching tasks for user | user_id={user_id}")
        user_tasks = get_user_tasks(user_id)
        logger.info(f"SERVICE: Retrieved tasks | user_id={user_id} | count={len(user_tasks)}")
        return user_tasks

    except Exception as e:
        logger.error(f"SERVICE: Failed to fetch user tasks | error={str(e)}")
        raise


def complete_task(user_id: int, task_id: int) -> Dict:
    """Mark a task as completed for a user."""
    try:
        logger.info(f"SERVICE: Completing task | user_id={user_id} | task_id={task_id}")
        user_task = complete_user_task(user_id, task_id)
        if user_task:
            logger.info(f"SERVICE: Task completed | user_id={user_id} | task_id={task_id}")
            return user_task
        else:
            logger.warning(f"SERVICE: Task not found | user_id={user_id} | task_id={task_id}")
            return None

    except Exception as e:
        logger.error(f"SERVICE: Failed to complete task | error={str(e)}")
        raise