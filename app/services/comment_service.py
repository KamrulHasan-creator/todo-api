"""Business logic for admin comments on tasks."""
from sqlalchemy.orm import Session, joinedload

from app.models.comment import Comment
from app.models.user import User
from app.services.task_service import admin_get_task_or_404


def add_comment(db: Session, task_id: int, author: User, comment_text: str) -> Comment:
    # Make sure the task actually exists first.
    admin_get_task_or_404(db, task_id)

    comment = Comment(
        task_id=task_id,
        user_id=author.id,  # author always comes from the authenticated admin's JWT
        comment=comment_text,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def list_comments(db: Session, task_id: int):
    # Make sure the task actually exists first.
    admin_get_task_or_404(db, task_id)

    return (
        db.query(Comment)
        .options(joinedload(Comment.author))
        .filter(Comment.task_id == task_id)
        .order_by(Comment.created_at.asc())
        .all()
    )
