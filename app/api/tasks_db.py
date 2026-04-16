from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session

from app.schemas.task import TaskCreate, TaskMultiCreate, TaskResponse
from app.services import task_db_service
from app.db.session import get_db
from app.utils.logger import logger

router = APIRouter()


@router.post("/", response_model=TaskResponse)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """Create a new DB-backed task."""
    try:
        logger.info(f"DB API: Creating task with title='{task.title}'")
        result = task_db_service.add_task(db, task.title)
        logger.info(f"DB API: Task created successfully with id={result.get('id')}")
        return result
    except Exception as e:
        logger.error(f"DB API: Failed to create task | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create DB task")


@router.post("/bulk", response_model=List[TaskResponse])
def create_multiple_tasks(tasks: TaskMultiCreate, db: Session = Depends(get_db)):
    """Create multiple DB-backed tasks."""
    try:
        logger.info(f"DB API: Creating multiple tasks | count={len(tasks.titles)}")
        result = task_db_service.add_multiple_tasks(db, tasks.titles)
        logger.info(f"DB API: Successfully created {len(result)} DB tasks")
        return result
    except Exception as e:
        logger.error(f"DB API: Failed to create multiple tasks | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create DB tasks")


@router.get("/", response_model=List[TaskResponse])
def get_tasks(db: Session = Depends(get_db)):
    """Retrieve all DB-backed tasks."""
    try:
        logger.info("DB API: Fetching all DB tasks")
        result = task_db_service.get_all_tasks(db)
        logger.info(f"DB API: Retrieved {len(result)} DB tasks")
        return result
    except Exception as e:
        logger.error(f"DB API: Failed to fetch DB tasks | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch DB tasks")


@router.patch("/{task_id}", response_model=TaskResponse)
def complete_task(task_id: str, db: Session = Depends(get_db)):
    """Mark a DB-backed task complete."""
    try:
        logger.info(f"DB API: Completing DB task | id={task_id}")
        task = task_db_service.complete_task(db, task_id)
        if not task:
            logger.warning(f"DB API: Task not found | id={task_id}")
            raise HTTPException(status_code=404, detail="DB task not found")
        logger.info(f"DB API: Task marked as completed | id={task_id}")
        return task
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"DB API: Failed to complete DB task | id={task_id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to complete DB task")
