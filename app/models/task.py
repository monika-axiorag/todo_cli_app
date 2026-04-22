from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Task(Base):
    """Global task definition - unique by title, can be owned by multiple users."""
    __tablename__ = "tasks"
    __table_args__ = {"schema": "todo"}

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    title = Column(String, nullable=False, unique=True, index=True)
    description = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationship to UserTask junction table
    user_tasks = relationship("UserTask", back_populates="task", cascade="all, delete-orphan")


class UserTask(Base):
    """Junction table tracking user ownership and completion status of tasks."""
    __tablename__ = "user_tasks"
    __table_args__ = (
        UniqueConstraint('user_id', 'task_id', name='uq_user_task'),
        {"schema": "todo"},
    )

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, ForeignKey("todo.users.id"), nullable=False, index=True)
    task_id = Column(Integer, ForeignKey("todo.tasks.id"), nullable=False, index=True)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="user_tasks")
    task = relationship("Task", back_populates="user_tasks")