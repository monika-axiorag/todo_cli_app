from typing import List, Optional

from sqlalchemy.orm import Session

from app.storage.db_store import add_multiple_tasks as db_add_multiple_tasks
from app.storage.db_store import add_task as db_add_task
from app.storage.db_store import complete_task as db_complete_task
from app.storage.db_store import get_all_tasks as db_get_all_tasks
from app.utils.logger import logger


def _task_to_dict(task) -> dict:
    return {
        "id": task.id,
        "title": task.title,
        "completed": task.completed,
    }


def add_task(db: Session, title: str) -> dict:
    """Create and persist a new task in the database."""
    logger.info(f"DB SERVICE: Adding task | title='{title}'")
    task = db_add_task(db, title)
    return _task_to_dict(task)


def add_multiple_tasks(db: Session, titles: List[str]) -> List[dict]:
    """Create and persist multiple tasks in the database."""
    logger.info(f"DB SERVICE: Adding multiple tasks | count={len(titles)}")
    tasks = db_add_multiple_tasks(db, titles)
    return [_task_to_dict(task) for task in tasks]


def get_all_tasks(db: Session) -> List[dict]:
    """Return all tasks from the database."""
    logger.info("DB SERVICE: Fetching all tasks")
    tasks = db_get_all_tasks(db)
    return [_task_to_dict(task) for task in tasks]


def complete_task(db: Session, task_id: str) -> Optional[dict]:
    """Mark a database task as completed."""
    logger.info(f"DB SERVICE: Completing task | id={task_id}")
    task = db_complete_task(db, task_id)
    if not task:
        return None
    return _task_to_dict(task)
