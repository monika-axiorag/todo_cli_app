from pydantic import BaseModel, Field
from typing import List


class TaskCreate(BaseModel):
    """
    Schema for creating a single task.
    """
    title: str = Field(..., min_length=1, example="Buy milk")


class TaskMultiCreate(BaseModel):
    """
    Schema for creating multiple tasks.
    """
    titles: List[str] = Field(..., min_items=1, example=["Buy milk", "Read book"])


class TaskResponse(BaseModel):
    """
    Schema for returning task data.
    """
    id: str
    title: str
    completed: bool


class TaskComplete(BaseModel):
    """
    Schema to mark a task as complete.
    """
    completed: bool = True