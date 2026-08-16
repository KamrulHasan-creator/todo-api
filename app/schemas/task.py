"""
Pydantic schemas for tasks.

Note there is deliberately NO `user_id` field anywhere in the "create"
or "update" request schemas — the owner is always taken from the JWT
(see routers/tasks.py), never trusted from the request body.
"""
from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from app.models.task import TaskStatus, TaskPriority
from app.schemas.user import UserBasic


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.medium
    due_date: Optional[date] = None


class TaskUpdate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.medium
    due_date: Optional[date] = None


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class TaskOut(BaseModel):
    id: int
    user_id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: TaskPriority
    due_date: Optional[date]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskWithOwner(BaseModel):
    """Used by admin "task details" endpoint — includes owner info."""
    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: TaskPriority
    due_date: Optional[date]
    created_at: datetime
    updated_at: datetime
    user: UserBasic = Field(validation_alias="owner")

    class Config:
        from_attributes = True
        populate_by_name = True


class PaginatedTasks(BaseModel):
    items: List[TaskOut]
    total: int
    page: int
    page_size: int


class TaskSummary(BaseModel):
    total: int
    pending: int
    in_progress: int
    completed: int
