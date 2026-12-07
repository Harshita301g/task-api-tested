from typing import Optional

from sqlalchemy.orm import Session

from app.models import Priority, Status, Task
from app.schemas import TaskCreate, TaskUpdate


def create_task(db: Session, task_in: TaskCreate) -> Task:
    task = Task(**task_in.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task(db: Session, task_id: int) -> Optional[Task]:
    return db.get(Task, task_id)


def list_tasks(
    db: Session,
    status: Optional[Status] = None,
    priority: Optional[Priority] = None,
) -> list[Task]:
    query = db.query(Task)
    if status is not None:
        query = query.filter(Task.status == status)
    if priority is not None:
        query = query.filter(Task.priority == priority)
    return query.order_by(Task.id).all()


def update_task(db: Session, task: Task, task_in: TaskUpdate) -> Task:
    updates = task_in.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()


class ArchivedTaskError(Exception):
    """Raised when trying to complete a task that has been archived."""


def complete_task(db: Session, task: Task) -> Task:
    if task.status == Status.archived:
        raise ArchivedTaskError(f"task {task.id} is archived and cannot be completed")
    task.completed = True
    task.status = Status.done
    db.commit()
    db.refresh(task)
    return task
