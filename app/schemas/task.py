from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime


class TaskCreate(BaseModel):
    """Schema for creating a single task."""
    title: str = Field(
        ...,
        min_length=1,
        example="Buy milk",
        description="Title of the task"
    )
    description: Optional[str] = Field(
        None,
        example="Buy 2 liters of milk",
        description="Task description"
    )

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        """Ensure title is not just whitespace."""
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty or whitespace")
        return value


class TaskMultiCreate(BaseModel):
    """Schema for creating multiple tasks."""
    titles: List[str] = Field(
        ...,
        min_items=1,
        example=["Buy milk", "Read book"],
        description="List of task titles"
    )

    @field_validator("titles")
    @classmethod
    def validate_titles(cls, values: List[str]) -> List[str]:
        """Validate each title in the list."""
        cleaned_titles = []
        for title in values:
            title = title.strip()
            if not title:
                raise ValueError("Task titles cannot contain empty values")
            cleaned_titles.append(title)
        return cleaned_titles


class TaskResponse(BaseModel):
    """Schema for returning global task data."""
    id: int = Field(..., description="Unique task identifier")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    created_at: datetime = Field(..., description="Task creation timestamp")
    updated_at: datetime = Field(..., description="Task last update timestamp")

    class Config:
        from_attributes = True


class UserTaskResponse(BaseModel):
    """Schema for returning user's task data with completion status."""
    id: int = Field(..., description="Unique task identifier")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    completed: bool = Field(..., description="User's completion status for this task")
    user_task_id: int = Field(..., description="User-task relationship ID")

    class Config:
        from_attributes = True


class TaskComplete(BaseModel):
    """Schema to mark a task as complete."""
    completed: bool = Field(
        default=True,
        description="Mark task as completed"
    )


class UserBase(BaseModel):
    """Base schema for user data."""
    username: str = Field(..., min_length=1, max_length=100, description="Username")
    email: str = Field(..., description="User email")


class UserCreate(UserBase):
    """Schema for creating a user."""
    password: str = Field(..., min_length=6, description="User password")


class UserResponse(UserBase):
    """Schema for returning user data."""
    id: int = Field(..., description="Unique user identifier")
    created_at: datetime = Field(..., description="User creation timestamp")
    updated_at: datetime = Field(..., description="User last update timestamp")

    class Config:
        from_attributes = True



class UserLogin(BaseModel):
    """Schema for user login."""
    username: str = Field(..., min_length=1, description="Username")
    password: str = Field(..., min_length=6, description="Password")


class TokenResponse(BaseModel):
    """Schema for JWT token response."""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    user: UserResponse = Field(..., description="User information")


class OAuthResponse(BaseModel):
    """Schema for OAuth login response."""
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    user: UserResponse = Field(..., description="User information")


class UserWithTasks(UserResponse):
    """Schema for returning user with their tasks."""
    
    tasks: List[TaskResponse] = Field(
        default_factory=list,
        description="List of user's tasks"
    )

    class Config:
        from_attributes = True

class UserStats(BaseModel):
    """Schema for user statistics."""
    user_id: int = Field(..., description="User ID")
    total_tasks: int = Field(..., description="Total number of tasks")
    completed_tasks: int = Field(..., description="Number of completed tasks")
    pending_tasks: int = Field(..., description="Number of pending tasks")