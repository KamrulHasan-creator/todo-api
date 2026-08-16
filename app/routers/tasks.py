"""
Task routes for the normal authenticated user (their OWN tasks only).

IMPORTANT: `/summary` is declared BEFORE `/{task_id}` — otherwise
FastAPI would try to parse "summary" as a task_id and fail.
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.task import TaskStatus, TaskPriority
from app.schemas.task import TaskCreate, TaskUpdate, TaskStatusUpdate, TaskOut, PaginatedTasks, TaskSummary
from app.schemas.common import ApiResponse
from app.services import task_service

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.post(
    "",
    response_model=ApiResponse[TaskOut],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Creates a task owned by the currently authenticated user. Starts with status 'pending'.",
)
def create_task(
    payload: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = task_service.create_task(db, current_user, payload)
    return ApiResponse(success=True, message="Task created successfully", data=task)


@router.get(
    "/summary",
    response_model=ApiResponse[TaskSummary],
    summary="Get the current user's task counts",
    description="Returns total/pending/in_progress/completed counts for the authenticated user's own tasks.",
)
def user_task_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    summary = task_service.get_user_task_summary(db, current_user.id)
    return ApiResponse(success=True, message="Task summary fetched successfully", data=summary)


@router.get(
    "",
    response_model=ApiResponse[PaginatedTasks],
    summary="List my tasks",
    description="Returns the authenticated user's own tasks, with optional status/priority filters and pagination.",
)
def list_tasks(
    status_filter: Optional[TaskStatus] = Query(None, alias="status"),
    priority_filter: Optional[TaskPriority] = Query(None, alias="priority"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items, total = task_service.list_user_tasks(
        db, current_user.id, status_filter, priority_filter, page, page_size
    )
    data = PaginatedTasks(items=items, total=total, page=page, page_size=page_size)
    return ApiResponse(success=True, message="Tasks fetched successfully", data=data)


@router.get(
    "/{task_id}",
    response_model=ApiResponse[TaskOut],
    summary="Get one of my tasks",
    description="Returns 404 (not 403) if the task doesn't exist OR belongs to someone else — prevents ID probing.",
)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = task_service.get_owned_task_or_404(db, task_id, current_user.id)
    return ApiResponse(success=True, message="Task fetched successfully", data=task)


@router.put(
    "/{task_id}",
    response_model=ApiResponse[TaskOut],
    summary="Update one of my tasks",
    description="Updates title/description/priority/due_date of a task owned by the current user.",
)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = task_service.update_task(db, task_id, current_user.id, payload)
    return ApiResponse(success=True, message="Task updated successfully", data=task)


@router.patch(
    "/{task_id}/status",
    response_model=ApiResponse[TaskOut],
    summary="Update a task's status",
    description="Moves a task between pending / in_progress / completed.",
)
def update_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = task_service.update_task_status(db, task_id, current_user.id, payload.status)
    return ApiResponse(success=True, message="Task status updated successfully", data=task)


@router.delete(
    "/{task_id}",
    response_model=ApiResponse[None],
    summary="Delete one of my tasks",
)
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task_service.delete_task(db, task_id, current_user.id)
    return ApiResponse(success=True, message="Task deleted successfully", data=None)
