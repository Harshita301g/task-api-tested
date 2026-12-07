from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator

from app.models import Priority, Status


def _reject_past_due_date(value: Optional[datetime]) -> Optional[datetime]:
    if value is None:
        return value
    now = datetime.now(timezone.utc)
    compare = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if compare < now:
        raise ValueError("due_date cannot be in the past")
    return value


class TaskCreate(BaseModel):
    title: str
    description: str = ""
    priority: Priority = Priority.medium
    status: Status = Status.todo
    due_date: Optional[datetime] = None

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title must not be blank")
        return v

    @field_validator("due_date")
    @classmethod
    def due_date_not_past(cls, v: Optional[datetime]) -> Optional[datetime]:
        return _reject_past_due_date(v)


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[Priority] = None
    status: Optional[Status] = None
    due_date: Optional[datetime] = None

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("title must not be blank")
        return v

    @field_validator("due_date")
    @classmethod
    def due_date_not_past(cls, v: Optional[datetime]) -> Optional[datetime]:
        return _reject_past_due_date(v)


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    priority: Priority
    status: Status
    due_date: Optional[datetime]
    completed: bool
