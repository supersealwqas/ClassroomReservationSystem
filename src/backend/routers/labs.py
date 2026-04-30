from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.lab import LabResponse, LabAvailabilityResponse, LabUpdate
from ..services import lab_service
from ..dependencies import get_current_user, require_role

router = APIRouter()


@router.get("/", response_model=list[LabResponse])
def list_labs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    labs = lab_service.get_all_labs(db)
    return labs


@router.get("/{lab_id}", response_model=LabResponse)
def get_lab(
    lab_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return lab_service.get_lab(db, lab_id)


@router.put("/{lab_id}", response_model=LabResponse)
def update_lab(
    lab_id: int,
    request: LabUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    return lab_service.update_lab(db, lab_id, capacity=request.capacity, description=request.description)


@router.get("/{lab_id}/availability", response_model=LabAvailabilityResponse)
def get_lab_availability(
    lab_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return lab_service.get_lab_availability(db, lab_id)
