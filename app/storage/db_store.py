import uuid
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.task import Task
from app.utils.logger import logger

def generate_id(tasks):
    if not tasks:
        return 1
    return max(int(task.id) for task in tasks) + 1

def get_task_by_id(db: Session, task_id: str) -> Optional[Task]:
    """Return a task by id or None if not found."""
    return db.query(Task).filter(Task.id == task_id).first()


def get_all_tasks(db: Session) -> List[Task]:
    """Return all tasks stored in the database."""
    tasks = db.query(Task).all()
    logger.info(f"DB STORAGE: Loaded tasks | count={len(tasks)}")
    return tasks


def add_task(db: Session, title: str) -> Task:
    """Add a task to the database and return the created model."""
    tasks = get_all_tasks(db)
    new_id = generate_id(tasks)
    task = Task(id=str(new_id), title=title, completed=False)
    db.add(task)
    db.commit()
    db.refresh(task)
    logger.info(f"DB STORAGE: Task created | id={task.id}")
    return task


def add_multiple_tasks(db: Session, titles: List[str]) -> List[Task]:
    """Add multiple tasks to the database in one transaction."""
    tasks = []
    for title in titles:
        task = Task(id=str(uuid.uuid4()), title=title, completed=False)
        db.add(task)
        tasks.append(task)

    db.commit()
    for task in tasks:
        db.refresh(task)

    logger.info(f"DB STORAGE: Bulk tasks created | count={len(tasks)}")
    return tasks


def complete_task(db: Session, task_id: str) -> Optional[Task]:
    """Mark a task completed and return the updated task."""
    task = get_task_by_id(db, task_id)
    if not task:
        logger.warning(f"DB STORAGE: Task not found | id={task_id}")
        return None

    task.completed = True
    db.commit()
    db.refresh(task)

    logger.info(f"DB STORAGE: Task completed | id={task_id}")
    return task
