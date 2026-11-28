"""Pydantic schemas for request/response validation."""

from datetime import datetime

from pydantic import BaseModel


# ---- Users ----
class UserBase(BaseModel):
    email: str
    username: str
    quota_mb: int = 100


class UserCreate(UserBase):
    password: str


class UserRead(UserBase):
    id: int
    used_mb: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ---- Files ----
class FileBase(BaseModel):
    filename: str
    original_filename: str
    content_type: str
    size_bytes: int
    is_image: bool = False


class FileCreate(FileBase):
    pass


class FileRead(FileBase):
    id: int
    storage_path: str
    thumbnail_path: str | None = None
    owner_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ---- Auth ----
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: str | None = None


# ---- Generic ----
class Message(BaseModel):
    detail: str
