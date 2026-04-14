from fastapi import APIRouter, HTTPException
from app.schemas.task import TaskCreate, TaskMultiCreate, TaskResponse
from app.services import task_service
from typing import List

router = APIRouter()


@router.post("/", response_model=dict)
def create_task(task: TaskCreate):
    """
    Create a new task.

    Args:
        task (TaskCreate): Task input schema.

    Returns:
        dict: Created task.
    """
    return task_service.add_task(task.title)


@router.post("/bulk", response_model=List[TaskResponse])
def create_multiple_tasks(tasks: TaskMultiCreate):
    """
    Create multiple tasks.

    Args:
        tasks (TaskMultiCreate): List of task titles.

    Returns:
        list: Created tasks.
    """
    return task_service.add_multiple_tasks(tasks.titles)


@router.get("/", response_model=List[TaskResponse])
def get_tasks():
    """
    Get all tasks.
    """
    return task_service.get_all_tasks()


@router.patch("/{task_id}")
def complete_task(task_id: str):
    """
    Mark task as completed.
    """
    task = task_service.complete_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task