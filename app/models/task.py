from sqlalchemy import Column, String, Boolean
from app.db.base import Base


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = {"schema": "todo"} 

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    completed = Column(Boolean, default=False)