from typing import List, Optional, Dict

from sqlalchemy.orm import Session

from app.storage.db_store import (
    add_task_for_user,
    add_multiple_tasks_for_user,
    get_user_tasks,
    complete_user_task,
)
from app.utils.logger import logger


def _user_task_to_dict(user_task) -> dict:
    """Convert UserTask ORM object to dictionary."""
    return {
        "id": user_task.task_id,
        "title": user_task.task.title,
        "description": user_task.task.description,
        "completed": user_task.completed,
        "user_task_id": user_task.id,
    }


def add_task(db: Session, user_id: int, title: str, description: str = None) -> dict:
    """Create or reference a task and add it to user's task list."""
    logger.info(f"DB SERVICE: Adding task for user | user_id={user_id} | title='{title}'")
    user_task = add_task_for_user(db, user_id, title, description)
    return _user_task_to_dict(user_task)


def add_multiple_tasks(db: Session, user_id: int, tasks: List[Dict[str, Optional[str]]]) -> List[dict]:
    """Add multiple tasks for a user."""
    logger.info(f"DB SERVICE: Adding multiple tasks for user | user_id={user_id} | count={len(tasks)}")
    user_tasks = add_multiple_tasks_for_user(db, user_id, tasks)
    return [_user_task_to_dict(ut) for ut in user_tasks]


def get_user_tasks_service(db: Session, user_id: int) -> List[dict]:
    """Get all tasks for a specific user."""
    logger.info(f"DB SERVICE: Fetching tasks for user | user_id={user_id}")
    user_tasks = get_user_tasks(db, user_id)
    return [_user_task_to_dict(ut) for ut in user_tasks]


def complete_task(db: Session, user_id: int, task_id: int) -> Optional[dict]:
    """Mark a task as completed for a user."""
    logger.info(f"DB SERVICE: Completing task | user_id={user_id} | task_id={task_id}")
    user_task = complete_user_task(db, user_id, task_id)
    if not user_task:
        return None
    return _user_task_to_dict(user_task)
