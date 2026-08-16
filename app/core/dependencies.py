"""
Reusable FastAPI dependencies for authentication & authorization.

How it works:
1. `get_current_user` reads the `Authorization: Bearer <token>` header,
   decodes the JWT, and loads the matching user from the DB. If the
   token is missing/invalid/expired, or the user no longer exists,
   it raises 401 Unauthorized.
2. `require_roles(...)` wraps `get_current_user` and additionally
   checks the user's role. If they don't have permission, it raises
   403 Forbidden. This is how admin-only routes are protected.

Every protected route just adds one of these as a dependency —
FastAPI runs it before the route body, so business logic never has
to manually check headers or tokens.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User, UserRole

# Tells FastAPI/Swagger where the login endpoint is, so the "Authorize"
# button in /docs knows how to fetch a token.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception

    user_id = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise credentials_exception

    return user


def require_roles(*allowed_roles: UserRole):
    """
    Factory that returns a dependency checking the current user's role
    is one of `allowed_roles`. Usage:

        @router.get("/admin/tasks")
        def list_all_tasks(admin: User = Depends(require_roles(UserRole.admin, UserRole.super_admin))):
            ...
    """

    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )
        return current_user

    return role_checker
