from datetime import date

from pydantic import BaseModel, ConfigDict


class LabUpdate(BaseModel):
    capacity: int | None = None
    description: str | None = None


class LabResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    capacity: int
    description: str | None = None


class AvailabilitySlot(BaseModel):
    date: date
    am_available: bool
    pm_available: bool


class LabAvailabilityResponse(BaseModel):
    lab_id: int
    lab_name: str
    slots: list[AvailabilitySlot]
