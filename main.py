# main.py
from collections.abc import Iterator
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Field, Session, SQLModel, create_engine, delete, select

from models import Task, TaskCreate, TaskPriority, TaskStatus, TaskUpdate

DB_PATH = Path(__file__).resolve().parent / "tasks.db"
engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False},
)


class TaskRecord(SQLModel, table=True):
    __tablename__ = "tasks"

    id: str = Field(primary_key=True)
    title: str
    description: Optional[str] = None
    status: str
    priority: str
    assignee: Optional[str] = None
    created_at: datetime


def create_db() -> None:
    SQLModel.metadata.create_all(engine)


class TaskDatabase:
    """Los tests importan DB y vacían el almacén con DB.clear()."""

    def clear(self) -> None:
        create_db()
        with Session(engine) as session:
            session.exec(delete(TaskRecord))
            session.commit()


DB = TaskDatabase()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_db()
    yield


app = FastAPI(title="tasks-service", lifespan=lifespan)
create_db()


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


def to_task(row: TaskRecord) -> Task:
    return Task(
        id=row.id,
        title=row.title,
        description=row.description,
        status=row.status,
        priority=row.priority,
        assignee=row.assignee,
        created_at=row.created_at,
    )


def record_from_task(task: Task) -> TaskRecord:
    return TaskRecord(
        id=task.id,
        title=task.title,
        description=task.description,
        status=task.status.value,
        priority=task.priority.value,
        assignee=str(task.assignee) if task.assignee is not None else None,
        created_at=task.created_at,
    )


def fill_record(row: TaskRecord, task: Task) -> None:
    row.title = task.title
    row.description = task.description
    row.status = task.status.value
    row.priority = task.priority.value
    row.assignee = str(task.assignee) if task.assignee is not None else None


def get_or_404(session: Session, task_id: str) -> TaskRecord:
    row = session.get(TaskRecord, task_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return row


@app.post("/tasks", status_code=201)
def create_task(payload: TaskCreate, session: Session = Depends(get_session)) -> Task:
    task = Task(**payload.model_dump())
    row = record_from_task(task)
    session.add(row)
    session.commit()
    session.refresh(row)
    return to_task(row)


@app.get("/tasks")
def list_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    session: Session = Depends(get_session),
) -> list[Task]:
    statement = select(TaskRecord)
    if status is not None:
        statement = statement.where(TaskRecord.status == status.value)
    if priority is not None:
        statement = statement.where(TaskRecord.priority == priority.value)
    rows = session.exec(statement).all()
    return [to_task(row) for row in rows]


@app.get("/tasks/{task_id}")
def get_task(task_id: str, session: Session = Depends(get_session)) -> Task:
    return to_task(get_or_404(session, task_id))


@app.patch("/tasks/{task_id}")
def update_task(
    task_id: str,
    payload: TaskUpdate,
    session: Session = Depends(get_session),
) -> Task:
    row = get_or_404(session, task_id)
    updated = to_task(row).model_copy(update=payload.model_dump(exclude_unset=True))
    fill_record(row, updated)
    session.add(row)
    session.commit()
    session.refresh(row)
    return to_task(row)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: str, session: Session = Depends(get_session)) -> None:
    row = get_or_404(session, task_id)
    session.delete(row)
    session.commit()
