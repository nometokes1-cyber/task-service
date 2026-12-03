from datetime import datetime
from pathlib import Path
from typing import Optional

from sqlmodel import Field, Session, SQLModel, create_engine, delete, select

from models import Task, TaskCreate, TaskPriority, TaskStatus, TaskUpdate

DB_PATH = Path(__file__).resolve().parent / "tasks.db"
engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False},
)


class TaskNotFoundError(Exception):
    """La tarea pedida no existe."""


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


def _get_row(session: Session, task_id: str) -> TaskRecord:
    row = session.get(TaskRecord, task_id)
    if row is None:
        raise TaskNotFoundError(task_id)
    return row


def create_task(session: Session, payload: TaskCreate) -> Task:
    task = Task(**payload.model_dump())
    row = record_from_task(task)
    session.add(row)
    session.commit()
    session.refresh(row)
    return to_task(row)


def list_tasks(
    session: Session,
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
) -> list[Task]:
    statement = select(TaskRecord)
    if status is not None:
        statement = statement.where(TaskRecord.status == status.value)
    if priority is not None:
        statement = statement.where(TaskRecord.priority == priority.value)
    rows = session.exec(statement).all()
    return [to_task(row) for row in rows]


def get_task(session: Session, task_id: str) -> Task:
    return to_task(_get_row(session, task_id))


def update_task(session: Session, task_id: str, payload: TaskUpdate) -> Task:
    row = _get_row(session, task_id)
    updated = to_task(row).model_copy(update=payload.model_dump(exclude_unset=True))
    fill_record(row, updated)
    session.add(row)
    session.commit()
    session.refresh(row)
    return to_task(row)


def delete_task(session: Session, task_id: str) -> None:
    row = _get_row(session, task_id)
    session.delete(row)
    session.commit()


create_db()
