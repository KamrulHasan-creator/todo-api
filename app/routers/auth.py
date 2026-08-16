"""
Authentication routes: register + login.

Login uses OAuth2PasswordRequestForm-compatible JSON here (LoginRequest)
so Swagger's "Authorize" button and simple JSON clients both work.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user import UserCreate, UserOut
from app.schemas.auth import LoginRequest, Token
from app.schemas.common import ApiResponse
from app.services import auth_service

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=ApiResponse[UserOut],
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Creates a new account. Role is always set to 'user' — it cannot be chosen by the client.",
)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    user = auth_service.register_user(db, payload)
    return ApiResponse(success=True, message="User registered successfully", data=user)


@router.post(
    "/login",
    response_model=Token,
    summary="Log in and receive a JWT access token",
    description="Send email + password. On success returns a bearer token to use in the Authorization header.",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    access_token = auth_service.login_user(db, payload)
    return Token(access_token=access_token, token_type="bearer")
