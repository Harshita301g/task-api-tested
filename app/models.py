import enum

from sqlalchemy import Boolean, Column, DateTime, Enum, Integer, String

from app.database import Base


class Priority(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"


class Status(str, enum.Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"
    archived = "archived"


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True, default="")
    priority = Column(Enum(Priority), nullable=False, default=Priority.medium)
    status = Column(Enum(Status), nullable=False, default=Status.todo)
    due_date = Column(DateTime, nullable=True)
    completed = Column(Boolean, nullable=False, default=False)
