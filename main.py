# main.py
from fastapi import FastAPI, HTTPException
from typing import Optional
from models import Task, TaskCreate, TaskPriority, TaskStatus, TaskUpdate

app = FastAPI(title="tasks-service")
DB: dict[str, Task] = {}


def get_or_404(task_id: str) -> Task:
    task = DB.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/tasks", status_code=201)
def create_task(payload: TaskCreate) -> Task:
    task = Task(**payload.model_dump())
    DB[task.id] = task
    return task


@app.get("/tasks")
def list_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
) -> list[Task]:
    items = list(DB.values())
    if status is not None:
        items = [t for t in items if t.status == status]
    if priority is not None:
        items = [t for t in items if t.priority == priority]
    return items


@app.get("/tasks/{task_id}")
def get_task(task_id: str) -> Task:
    return get_or_404(task_id)


@app.patch("/tasks/{task_id}")
def update_task(task_id: str, payload: TaskUpdate) -> Task:
    task = get_or_404(task_id)
    updated = task.model_copy(update=payload.model_dump(exclude_unset=True))
    DB[task_id] = updated
    return updated


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: str) -> None:
    get_or_404(task_id)
    del DB[task_id]