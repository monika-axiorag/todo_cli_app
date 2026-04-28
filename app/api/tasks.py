from fastapi import APIRouter, HTTPException, Depends
from typing import List
from sqlalchemy.orm import Session

from app.schemas.task import TaskCreate, TaskMultiCreate, UserTaskResponse
from app.services import task_service
from app.dependencies import get_current_user
from app.db.session import get_db
from app.utils.logger import logger

router = APIRouter()


@router.post("/", response_model=UserTaskResponse)
def create_task(task: TaskCreate, current_user = Depends(get_current_user)):
    """Create a task for the current user."""
    try:
        logger.info(f"FILE API: Creating task for user | user_id={current_user.id} | title='{task.title}'")
        result = task_service.add_task(current_user.id, task.title, task.description)
        logger.info(f"FILE API: Task created for user | user_id={current_user.id} | task_id={result.get('id')}")
        return result
    except Exception as e:
        logger.error(f"FILE API: Failed to create task | user_id={current_user.id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create task")


@router.post("/bulk", response_model=List[UserTaskResponse])
def create_multiple_tasks(tasks: TaskMultiCreate, current_user = Depends(get_current_user)):
    """Create multiple tasks for the current user."""
    try:
        task_dicts = [{"title": t.title, "description": t.description} for t in tasks.tasks]
        logger.info(f"FILE API: Creating multiple tasks for user | user_id={current_user.id} | count={len(task_dicts)}")
        result = task_service.add_multiple_tasks(current_user.id, task_dicts)
        logger.info(f"FILE API: Successfully created {len(result)} tasks for user | user_id={current_user.id}")
        return result
    except Exception as e:
        logger.error(f"FILE API: Failed to create multiple tasks | user_id={current_user.id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create tasks")


@router.get("/", response_model=List[UserTaskResponse])
def get_tasks(current_user = Depends(get_current_user)):
    """Retrieve all tasks for the current user."""
    try:
        logger.info(f"FILE API: Fetching tasks for user | user_id={current_user.id}")
        result = task_service.get_user_tasks_service(current_user.id)
        logger.info(f"FILE API: Retrieved {len(result)} tasks for user | user_id={current_user.id}")
        return result
    except Exception as e:
        logger.error(f"FILE API: Failed to fetch tasks | user_id={current_user.id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch tasks")


@router.patch("/{task_id}", response_model=UserTaskResponse)
def complete_task(task_id: int, current_user = Depends(get_current_user)):
    """Mark a task as completed for the current user."""
    try:
        logger.info(f"FILE API: Completing task | user_id={current_user.id} | task_id={task_id}")
        result = task_service.complete_task(current_user.id, task_id)
        if not result:
            logger.warning(f"FILE API: Task not found for user | user_id={current_user.id} | task_id={task_id}")
            raise HTTPException(status_code=404, detail="Task not found")
        logger.info(f"FILE API: Task completed | user_id={current_user.id} | task_id={task_id}")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"FILE API: Failed to complete task | user_id={current_user.id} | task_id={task_id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to complete task")

        logger.info(f"API: Retrieved {len(result)} tasks")
        return result

    except Exception as e:
        logger.error(f"API: Failed to fetch tasks | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch tasks")


@router.patch("/{task_id}", response_model=UserTaskResponse)
def complete_task(task_id: str):
    """
    Mark a task as completed.

    Args:
        task_id (str): Unique identifier of the task.

    Returns:
        TaskResponse: Updated task with completed status.

    Raises:
        HTTPException:
            - 404 if task not found
            - 500 if update fails
    """
    try:
        logger.info(f"API: Completing task | id={task_id}")

        task = task_service.complete_task(task_id)

        if not task:
            logger.warning(f"API: Task not found | id={task_id}")
            raise HTTPException(status_code=404, detail="Task not found")

        logger.info(f"API: Task marked as completed | id={task_id}")
        return task

    except HTTPException:
        # re-raise known HTTP errors
        raise

    except Exception as e:
        logger.error(f"API: Failed to complete task | id={task_id} | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to complete task")