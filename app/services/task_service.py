"""
Business logic for tasks: create, list (with pagination/filters),
detail, update, status update, delete, and dashboard summaries.

Ownership rule: a normal user may only touch their OWN tasks. Instead
of returning 403 (which confirms "yes, this task exists but isn't
yours"), we return 404 for tasks that aren't the caller's — this
prevents attackers from probing which task IDs exist (IDOR / resource
enumeration protection).
"""
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func

from app.models.task import Task, TaskStatus, TaskPriority
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate


def create_task(db: Session, owner: User, payload: TaskCreate) -> Task:
    task = Task(
        user_id=owner.id,  # owner always comes from the authenticated JWT user, never the request body
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        due_date=payload.due_date,
        status=TaskStatus.pending,  # every new task starts as pending
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_owned_task_or_404(db: Session, task_id: int, owner_id: int) -> Task:
    """Fetch a task but only if it belongs to `owner_id`; else 404."""
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == owner_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


def list_user_tasks(
    db: Session,
    owner_id: int,
    status_filter: Optional[TaskStatus],
    priority_filter: Optional[TaskPriority],
    page: int,
    page_size: int,
):
    query = db.query(Task).filter(Task.user_id == owner_id)
    if status_filter:
        query = query.filter(Task.status == status_filter)
    if priority_filter:
        query = query.filter(Task.priority == priority_filter)

    total = query.count()
    items = (
        query.order_by(Task.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return items, total


def update_task(db: Session, task_id: int, owner_id: int, payload: TaskUpdate) -> Task:
    task = get_owned_task_or_404(db, task_id, owner_id)
    task.title = payload.title
    task.description = payload.description
    task.priority = payload.priority
    task.due_date = payload.due_date
    db.commit()
    db.refresh(task)
    return task


def update_task_status(db: Session, task_id: int, owner_id: int, new_status: TaskStatus) -> Task:
    task = get_owned_task_or_404(db, task_id, owner_id)
    task.status = new_status
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int, owner_id: int) -> None:
    task = get_owned_task_or_404(db, task_id, owner_id)
    db.delete(task)
    db.commit()


def get_user_task_summary(db: Session, owner_id: int) -> dict:
    rows = (
        db.query(Task.status, func.count(Task.id))
        .filter(Task.user_id == owner_id)
        .group_by(Task.status)
        .all()
    )
    counts = {status_value.value: 0 for status_value in TaskStatus}
    total = 0
    for status_value, count in rows:
        counts[status_value.value] = count
        total += count
    return {"total": total, **counts}


# ---------------------------------------------------------------------
# Admin-facing queries: no ownership restriction, but support filtering
# by user_id/status/priority + pagination.
# ---------------------------------------------------------------------


def admin_list_tasks(
    db: Session,
    user_id_filter: Optional[int],
    status_filter: Optional[TaskStatus],
    priority_filter: Optional[TaskPriority],
    page: int,
    page_size: int,
):
    query = db.query(Task)
    if user_id_filter:
        query = query.filter(Task.user_id == user_id_filter)
    if status_filter:
        query = query.filter(Task.status == status_filter)
    if priority_filter:
        query = query.filter(Task.priority == priority_filter)

    total = query.count()
    items = (
        query.order_by(Task.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return items, total


def admin_get_task_or_404(db: Session, task_id: int) -> Task:
    task = (
        db.query(Task)
        .options(joinedload(Task.owner))
        .filter(Task.id == task_id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


def get_admin_task_summary(db: Session) -> dict:
    rows = db.query(Task.status, func.count(Task.id)).group_by(Task.status).all()
    counts = {status_value.value: 0 for status_value in TaskStatus}
    total = 0
    for status_value, count in rows:
        counts[status_value.value] = count
        total += count
    return {"total": total, **counts}
