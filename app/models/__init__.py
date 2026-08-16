"""
Importing all models here means a single `import app.models` (or
importing this package) registers every table with Base.metadata —
required for Alembic autogenerate to see them all.
"""
from app.models.user import User, UserRole  # noqa: F401
from app.models.task import Task, TaskStatus, TaskPriority  # noqa: F401
from app.models.comment import Comment  # noqa: F401
