"""
Shared response envelope so every endpoint returns the same shape:

    {"success": true/false, "message": "...", "data": {...}}
"""
from typing import Generic, TypeVar, Optional

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    success: bool
    message: str
    data: Optional[T] = None
