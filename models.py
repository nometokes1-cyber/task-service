# models.py
from enum import Enum
from datetime import datetime, timezone
from uuid import uuid4
from typing import Optional

from pydantic import BaseModel, Field, EmailStr


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


# Pydantic model for creating a task: title (required, 1-200),
# description (optional), status (default todo), priority (default medium),
# assignee (optional email)
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    priority: TaskPriority = TaskPriority.medium
    assignee: Optional[EmailStr] = None


# Full task model: adds id (uuid str) and created_at (iso timestamp)
class Task(TaskCreate):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# Partial update model (PATCH): all fields optional, same validation
class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    assignee: Optional[EmailStr] = None
