from fastapi import APIRouter, Depends, HTTPException,Request
from typing import List,Dict, Optional
from sqlalchemy.orm import Session

from app.schemas.task import TaskCreate, TaskMultiCreate, UserTaskResponse
from app.services import task_db_service
from app.dependencies import get_current_user,require_admin
from app.db.session import get_db
from app.utils.logger import logger
from app.utils.rate_limiter import limiter, RATE_LIMIT

router = APIRouter()


@router.post("/", response_model=UserTaskResponse)
@limiter.limit(RATE_LIMIT)
def create_task(request: Request,task: TaskCreate, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Create or reference a task for the current user."""
    try:
        logger.info(f"DB API: Creating task for user | user_id={current_user.id} | title='{task.title}'")
        result = task_db_service.add_task(db, current_user.id, task.title, task.description)
        logger.info(f"DB API: Task created/referenced for user | user_id={current_user.id} | task_id={result.get('id')}")
        return result
    except Exception as e:
        logger.error(f"DB API: Failed to create task for user | user_id={current_user.id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create task")


@router.post("/bulk", response_model=List[UserTaskResponse])
@limiter.limit(RATE_LIMIT)
def create_multiple_tasks(request: Request,tasks: TaskMultiCreate, current_user = Depends(require_admin), db: Session = Depends(get_db)):
    """Add multiple tasks for the current user."""
    try:
        task_dicts = [{"title": t.title, "description": t.description} for t in tasks.tasks]
        logger.info(f"DB API: Creating multiple tasks for user | user_id={current_user.id} | count={len(task_dicts)}")
        result = task_db_service.add_multiple_tasks(db, current_user.id, task_dicts)
        logger.info(f"DB API: Successfully added {len(result)} tasks for user | user_id={current_user.id}")
        return result
    except Exception as e:
        logger.error(f"DB API: Failed to create multiple tasks | user_id={current_user.id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create tasks")


@router.get("/", response_model=List[UserTaskResponse])
@limiter.limit("10/minute")
def get_user_tasks(request: Request,current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Retrieve all tasks for the current user."""
    try:
        logger.info(f"DB API: Fetching tasks for user | user_id={current_user.id}")
        result = task_db_service.get_user_tasks_service(db, current_user.id)
        logger.info(f"DB API: Retrieved {len(result)} tasks for user | user_id={current_user.id}")
        return result
    except Exception as e:
        logger.error(f"DB API: Failed to fetch tasks for user | user_id={current_user.id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch tasks")


@router.patch("/{task_id}", response_model=UserTaskResponse)
@limiter.limit(RATE_LIMIT)
def complete_task(request: Request,task_id: int, current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Mark a task as completed for the current user."""
    try:
        logger.info(f"DB API: Completing task for user | user_id={current_user.id} | task_id={task_id}")
        result = task_db_service.complete_task(db, current_user.id, task_id)
        if not result:
            logger.warning(f"DB API: Task not found for user | user_id={current_user.id} | task_id={task_id}")
            raise HTTPException(status_code=404, detail="Task not found for user")
        logger.info(f"DB API: Task marked as completed | user_id={current_user.id} | task_id={task_id}")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"DB API: Failed to complete task | user_id={current_user.id} | task_id={task_id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to complete task")
