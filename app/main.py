from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app import crud
from app.database import Base, engine, get_db
from app.models import Priority, Status
from app.schemas import TaskCreate, TaskOut, TaskUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task API", version="1.0.0")


@app.post("/tasks", response_model=TaskOut, status_code=http_status.HTTP_201_CREATED)
def create_task(task_in: TaskCreate, db: Session = Depends(get_db)):
    return crud.create_task(db, task_in)


@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(
    status: Optional[Status] = None,
    priority: Optional[Priority] = None,
    db: Session = Depends(get_db),
):
    return crud.list_tasks(db, status=status, priority=priority)


@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, task_in: TaskUpdate, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="task not found")
    return crud.update_task(db, task, task_in)


@app.delete("/tasks/{task_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="task not found")
    crud.delete_task(db, task)
    return None


@app.post("/tasks/{task_id}/complete", response_model=TaskOut)
def complete_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="task not found")
    try:
        return crud.complete_task(db, task)
    except crud.ArchivedTaskError as exc:
        raise HTTPException(status_code=http_status.HTTP_409_CONFLICT, detail=str(exc)) from exc
