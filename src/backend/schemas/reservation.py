from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

from .user import UserResponse
from .lab import LabResponse


class ReservationCreate(BaseModel):
    lab_id: int
    reserve_date: date
    time_slot: Literal["AM", "PM"]


class ReviewRequest(BaseModel):
    comment: str | None = None


class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student: UserResponse
    lab: LabResponse
    reserve_date: date
    time_slot: str
    status: str
    reviewer: UserResponse | None = None
    review_comment: str | None = None
    created_at: datetime
    updated_at: datetime


class ReservationListResponse(BaseModel):
    reservations: list[ReservationResponse]
    total: int
