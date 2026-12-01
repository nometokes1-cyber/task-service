# models.py
from enum import Enum
from datetime import datetime, timezone
from uuid import uuid4
from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    assignee: Optional[EmailStr] = None

class Task(TaskCreate):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Full task model: adds id (uuid str) and created_at (iso timestamp)

   
