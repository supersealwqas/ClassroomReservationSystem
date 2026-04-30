from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    username: str
    password: str
    role: Literal["student", "teacher", "admin"]
    name: str


class UserUpdate(BaseModel):
    name: str | None = None
    role: Literal["student", "teacher", "admin"] | None = None
    password: str | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    password: str
    role: str
    name: str
    created_at: datetime


class UserListResponse(BaseModel):
    users: list[UserResponse]
    total: int
