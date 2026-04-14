from fastapi import APIRouter, HTTPException
from typing import List

from app.schemas.task import TaskCreate, TaskMultiCreate, TaskResponse
from app.services import task_service
from app.utils.logger import logger

router = APIRouter()


@router.post("/", response_model=dict)
def create_task(task: TaskCreate):
    """
    Create a new task.

    Args:
        task (TaskCreate): Input schema containing task title.

    Returns:
        dict: Created task with id, title, and completion status.

    Raises:
        HTTPException: If task creation fails.
    """
    try:
        logger.info(f"API: Creating task with title='{task.title}'")

        result = task_service.add_task(task.title)

        logger.info(f"API: Task created successfully with id={result.get('id')}")
        return result

    except Exception as e:
        logger.error(f"API: Failed to create task | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create task")


@router.post("/bulk", response_model=List[TaskResponse])
def create_multiple_tasks(tasks: TaskMultiCreate):
    """
    Create multiple tasks.

    Args:
        tasks (TaskMultiCreate): Input schema containing list of titles.

    Returns:
        List[TaskResponse]: List of created tasks.

    Raises:
        HTTPException: If bulk creation fails.
    """
    try:
        logger.info(f"API: Creating multiple tasks | count={len(tasks.titles)}")

        result = task_service.add_multiple_tasks(tasks.titles)

        logger.info(f"API: Successfully created {len(result)} tasks")
        return result

    except Exception as e:
        logger.error(f"API: Failed to create multiple tasks | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create tasks")


@router.get("/", response_model=List[TaskResponse])
def get_tasks():
    """
    Retrieve all tasks.

    Returns:
        List[TaskResponse]: List of all tasks.

    Raises:
        HTTPException: If retrieval fails.
    """
    try:
        logger.info("API: Fetching all tasks")

        result = task_service.get_all_tasks()

        logger.info(f"API: Retrieved {len(result)} tasks")
        return result

    except Exception as e:
        logger.error(f"API: Failed to fetch tasks | error={str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch tasks")


@router.patch("/{task_id}", response_model=TaskResponse)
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