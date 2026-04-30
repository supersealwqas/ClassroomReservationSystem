from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.reservation import (
    ReservationCreate,
    ReservationResponse,
    ReservationListResponse,
    ReviewRequest,
)
from ..services import reservation_service
from ..dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
def create_reservation(
    request: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("student")),
):
    reservation = reservation_service.create_reservation(
        db, current_user.id, request.lab_id, request.reserve_date, request.time_slot
    )
    return reservation


@router.get("/", response_model=ReservationListResponse)
def list_reservations(
    status_filter: str | None = Query(None, alias="status", description="按状态过滤: pending, approved, rejected, cancelled"),
    lab_id: int | None = Query(None, description="按机房过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservations = reservation_service.list_reservations(
        db, current_user.id, current_user.role, status=status_filter, lab_id=lab_id
    )
    return ReservationListResponse(reservations=reservations, total=len(reservations))


@router.get("/{reservation_id}", response_model=ReservationResponse)
def get_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return reservation_service.get_reservation(db, reservation_id, current_user.id, current_user.role)


@router.put("/{reservation_id}/cancel", response_model=ReservationResponse)
def cancel_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("student")),
):
    return reservation_service.cancel_reservation(db, reservation_id, current_user.id)


@router.put("/{reservation_id}/approve", response_model=ReservationResponse)
def approve_reservation(
    reservation_id: int,
    request: ReviewRequest = ReviewRequest(),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    return reservation_service.approve_reservation(db, reservation_id, current_user.id, request.comment)


@router.put("/{reservation_id}/reject", response_model=ReservationResponse)
def reject_reservation(
    reservation_id: int,
    request: ReviewRequest = ReviewRequest(),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):
    return reservation_service.reject_reservation(db, reservation_id, current_user.id, request.comment)


@router.delete("/all", status_code=status.HTTP_204_NO_CONTENT)
def clear_all_reservations(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    reservation_service.clear_all_reservations(db)


@router.delete("/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    reservation_service.delete_reservation(db, reservation_id)
