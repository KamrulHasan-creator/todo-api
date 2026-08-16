"""
Application entrypoint.

Run with:  uvicorn app.main:app --reload
Docs at:   http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.database import Base, engine
from app import models  # noqa: F401  (registers all models with Base.metadata)
from app.routers import auth, tasks, admin

# Creates tables automatically on startup for convenience. In real
# production use, Alembic migrations (see alembic/) are the source of
# truth for schema changes — but this line is handy for a fresh clone.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Todo / Task Management API",
    description=(
        "A beginner-friendly, production-style Todo API built with FastAPI. "
        "Supports JWT authentication and role-based access for user / admin / super_admin."
    ),
    version="1.0.0",
)

# CORS: allow any frontend to call this API during development.
# Tighten `allow_origins` to your real frontend URL(s) before deploying.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------
# Global exception handlers — keep every error response in the same
# {"success": false, "message": "..."} shape described in the spec.
# ---------------------------------------------------------------------
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "message": exc.detail},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"success": False, "message": "Validation error", "errors": exc.errors()},
    )


app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(admin.router)


@app.get("/", tags=["Health"], summary="Health check")
def root():
    return {"success": True, "message": "Todo API is running"}
