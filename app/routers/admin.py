"""
Admin routes: monitor every user's tasks, view details, comment.

Every route here is protected with:

    Depends(require_roles(UserRole.admin, UserRole.super_admin))

so a normal `user` gets a 403 Forbidden automatically before the route
body even runs.
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.user import User, UserRole
from app.models.task import TaskStatus, TaskPriority
from app.schemas.task import TaskOut, TaskWithOwner, PaginatedTasks, TaskSummary
from app.schemas.comment import CommentCreate, CommentOut, CommentListResponse
from app.schemas.common import ApiResponse
from app.services import task_service, comment_service

router = APIRouter(prefix="/api/admin", tags=["Admin"])

admin_or_super = require_roles(UserRole.admin, UserRole.super_admin)


@router.get(
    "/tasks/summary",
    response_model=ApiResponse[TaskSummary],
    summary="Get task statistics across ALL users",
)
def admin_task_summary(
    admin: User = Depends(admin_or_super),
    db: Session = Depends(get_db),
):
    summary = task_service.get_admin_task_summary(db)
    return ApiResponse(success=True, message="Task summary fetched successfully", data=summary)


@router.get(
    "/tasks",
    response_model=ApiResponse[PaginatedTasks],
    summary="List every user's tasks",
    description="Filter by user_id, status, and/or priority. Paginated.",
)
def admin_list_tasks(
    user_id: Optional[int] = Query(None),
    status_filter: Optional[TaskStatus] = Query(None, alias="status"),
    priority_filter: Optional[TaskPriority] = Query(None, alias="priority"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    admin: User = Depends(admin_or_super),
    db: Session = Depends(get_db),
):
    items, total = task_service.admin_list_tasks(
        db, user_id, status_filter, priority_filter, page, page_size
    )
    data = PaginatedTasks(items=items, total=total, page=page, page_size=page_size)
    return ApiResponse(success=True, message="Tasks fetched successfully", data=data)


@router.get(
    "/tasks/{task_id}",
    response_model=ApiResponse[TaskWithOwner],
    summary="Get any task's details, including its owner",
)
def admin_get_task(
    task_id: int,
    admin: User = Depends(admin_or_super),
    db: Session = Depends(get_db),
):
    task = task_service.admin_get_task_or_404(db, task_id)
    return ApiResponse(success=True, message="Task fetched successfully", data=task)


@router.post(
    "/tasks/{task_id}/comments",
    response_model=ApiResponse[CommentOut],
    status_code=status.HTTP_201_CREATED,
    summary="Add a comment to a task",
)
def create_comment(
    task_id: int,
    payload: CommentCreate,
    admin: User = Depends(admin_or_super),
    db: Session = Depends(get_db),
):
    comment = comment_service.add_comment(db, task_id, admin, payload.comment)
    return ApiResponse(success=True, message="Comment added successfully", data=comment)


@router.get(
    "/tasks/{task_id}/comments",
    response_model=CommentListResponse,
    summary="List all comments on a task",
)
def get_comments(
    task_id: int,
    admin: User = Depends(admin_or_super),
    db: Session = Depends(get_db),
):
    comments = comment_service.list_comments(db, task_id)
    return CommentListResponse(data=comments)
