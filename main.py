# main.py
from collections.abc import Iterator
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session

import services
from models import Task, TaskCreate, TaskPriority, TaskStatus, TaskUpdate
from services import DB, TaskNotFoundError, engine


@asynccontextmanager
async def lifespan(_app: FastAPI):
    services.create_db()
    yield


app = FastAPI(title="tasks-service", lifespan=lifespan)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


@app.post("/tasks", status_code=201)
def create_task(payload: TaskCreate, session: Session = Depends(get_session)) -> Task:
    return services.create_task(session, payload)


@app.get("/tasks")
def list_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    session: Session = Depends(get_session),
) -> list[Task]:
    return services.list_tasks(session, status=status, priority=priority)


@app.get("/tasks/{task_id}")
def get_task(task_id: str, session: Session = Depends(get_session)) -> Task:
    try:
        return services.get_task(session, task_id)
    except TaskNotFoundError:
        raise HTTPException(status_code=404, detail="Task not found")


@app.patch("/tasks/{task_id}")
def update_task(
    task_id: str,
    payload: TaskUpdate,
    session: Session = Depends(get_session),
) -> Task:
    try:
        return services.update_task(session, task_id, payload)
    except TaskNotFoundError:
        raise HTTPException(status_code=404, detail="Task not found")


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: str, session: Session = Depends(get_session)) -> None:
    try:
        services.delete_task(session, task_id)
    except TaskNotFoundError:
        raise HTTPException(status_code=404, detail="Task not found")
