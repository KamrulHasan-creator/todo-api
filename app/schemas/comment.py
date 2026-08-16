"""Pydantic schemas for admin comments on tasks."""
from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

from app.schemas.user import UserBasic


class CommentCreate(BaseModel):
    comment: str = Field(..., min_length=1, max_length=2000)


class CommentOut(BaseModel):
    id: int
    comment: str
    user: UserBasic = Field(validation_alias="author")
    created_at: datetime

    class Config:
        from_attributes = True
        populate_by_name = True


class CommentListResponse(BaseModel):
    data: List[CommentOut]
