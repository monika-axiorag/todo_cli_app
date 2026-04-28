from typing import List, Optional ,Dict

from sqlalchemy.orm import Session

from app.models.task import Task, UserTask
from app.utils.logger import logger


def get_task_by_title(db: Session, title: str) -> Optional[Task]:
    """Get a task by title or None if not found."""
    return db.query(Task).filter(Task.title == title).first()


def get_task_by_id(db: Session, task_id: int) -> Optional[Task]:
    """Get a task by ID or None if not found."""
    return db.query(Task).filter(Task.id == task_id).first()


def get_or_create_task(db: Session, title: str, description: str = None) -> Task:
    """Get existing task by title or create a new one."""
    task = get_task_by_title(db, title)
    if task:
        logger.info(f"DB STORAGE: Task already exists | title={title} | id={task.id}")
        return task
    
    task = Task(title=title, description=description)
    db.add(task)
    db.commit()
    db.refresh(task)
    logger.info(f"DB STORAGE: New task created | title={title} | id={task.id}")
    return task


def add_task_for_user(db: Session, user_id: int, title: str, description: str = None) -> UserTask:
    """Add a task to a user. If task exists, reuse it; otherwise create new one."""
    # Get or create the task
    task = get_or_create_task(db, title, description)
    
    # Check if user already has this task
    existing = db.query(UserTask).filter(
        UserTask.user_id == user_id,
        UserTask.task_id == task.id
    ).first()
    
    if existing:
        logger.info(f"DB STORAGE: User already has task | user_id={user_id} | task_id={task.id}")
        return existing
    
    # Create user-task relationship
    user_task = UserTask(user_id=user_id, task_id=task.id, completed=False)
    db.add(user_task)
    db.commit()
    db.refresh(user_task)
    logger.info(f"DB STORAGE: UserTask created | user_id={user_id} | task_id={task.id}")
    return user_task


def add_multiple_tasks_for_user(db: Session, user_id: int, tasks: List[Dict[str, Optional[str]]]) -> List[UserTask]:
    """Add multiple tasks for a user in one transaction."""
    user_tasks = []
    
    for task_data in tasks:
        title = task_data["title"]
        description = task_data.get("description")
        
        # Get or create task
        task = get_or_create_task(db, title, description)
        
        # Check if user already has this task
        existing = db.query(UserTask).filter(
            UserTask.user_id == user_id,
            UserTask.task_id == task.id
        ).first()
        
        if not existing:
            user_task = UserTask(user_id=user_id, task_id=task.id, completed=False)
            db.add(user_task)
            user_tasks.append(user_task)
    
    db.commit()
    for ut in user_tasks:
        db.refresh(ut)
    
    logger.info(f"DB STORAGE: Bulk user-tasks created | user_id={user_id} | count={len(user_tasks)}")
    return user_tasks


def get_user_tasks(db: Session, user_id: int) -> List[UserTask]:
    """Get all tasks for a specific user."""
    user_tasks = db.query(UserTask).filter(UserTask.user_id == user_id).all()
    logger.info(f"DB STORAGE: Loaded user tasks | user_id={user_id} | count={len(user_tasks)}")
    return user_tasks


def get_all_tasks(db: Session) -> List[Task]:
    """Get all unique tasks in the database."""
    tasks = db.query(Task).all()
    logger.info(f"DB STORAGE: Loaded all tasks | count={len(tasks)}")
    return tasks


def complete_user_task(db: Session, user_id: int, task_id: int) -> Optional[UserTask]:
    """Mark a task as completed for a specific user."""
    user_task = db.query(UserTask).filter(
        UserTask.user_id == user_id,
        UserTask.task_id == task_id
    ).first()
    
    if not user_task:
        logger.warning(f"DB STORAGE: UserTask not found | user_id={user_id} | task_id={task_id}")
        return None
    
    user_task.completed = True
    db.commit()
    db.refresh(user_task)
    logger.info(f"DB STORAGE: UserTask completed | user_id={user_id} | task_id={task_id}")
    return user_task
