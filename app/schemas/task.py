from pydantic import BaseModel, Field, field_validator
from typing import List


class TaskCreate(BaseModel):
    """
    Schema for creating a single task.

    Validates that title is non-empty and trimmed.
    """
    title: str = Field(
        ...,
        min_length=1,
        example="Buy milk",
        description="Title of the task"
    )

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        """
        Ensure title is not just whitespace.
        """
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty or whitespace")
        return value


class TaskMultiCreate(BaseModel):
    """
    Schema for creating multiple tasks.

    Ensures at least one title and no empty values.
    """
    titles: List[str] = Field(
        ...,
        min_items=1,
        example=["Buy milk", "Read book"],
        description="List of task titles"
    )

    @field_validator("titles")
    @classmethod
    def validate_titles(cls, values: List[str]) -> List[str]:
        """
        Validate each title in the list.
        """
        cleaned_titles = []
        for title in values:
            title = title.strip()
            if not title:
                raise ValueError("Task titles cannot contain empty values")
            cleaned_titles.append(title)
        return cleaned_titles


class TaskResponse(BaseModel):
    """
    Schema for returning task data to client.
    """
    id: str = Field(..., description="Unique task identifier")
    title: str = Field(..., description="Task title")
    completed: bool = Field(..., description="Completion status")


class TaskComplete(BaseModel):
    """
    Schema to mark a task as complete.

    Defaults to True.
    """
    completed: bool = Field(
        default=True,
        description="Mark task as completed"
    )