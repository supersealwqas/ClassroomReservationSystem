from datetime import date, timedelta

from sqlalchemy.orm import Session
from sqlalchemy import func

from ..models.lab import Lab
from ..models.reservation import Reservation
from ..exceptions import not_found


def get_all_labs(db: Session) -> list[Lab]:
    return db.query(Lab).order_by(Lab.id).all()


def get_lab(db: Session, lab_id: int) -> Lab:
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise not_found("机房不存在")
    return lab


def update_lab(db: Session, lab_id: int, capacity: int | None = None, description: str | None = None) -> Lab:
    lab = get_lab(db, lab_id)
    if capacity is not None:
        if capacity < 1:
            from ..exceptions import bad_request
            raise bad_request("容量不能小于1")
        lab.capacity = capacity
    if description is not None:
        lab.description = description
    db.commit()
    db.refresh(lab)
    return lab


def get_lab_availability(db: Session, lab_id: int) -> dict:
    lab = get_lab(db, lab_id)

    today = date.today()
    end_date = today + timedelta(days=7)

    reservations = (
        db.query(Reservation.reserve_date, Reservation.time_slot, func.count(Reservation.id))
        .filter(
            Reservation.lab_id == lab_id,
            Reservation.reserve_date >= today,
            Reservation.reserve_date <= end_date,
            Reservation.status.in_(["pending", "approved"]),
        )
        .group_by(Reservation.reserve_date, Reservation.time_slot)
        .all()
    )

    booked = {}
    for res_date, time_slot, count in reservations:
        booked[(res_date, time_slot)] = count

    slots = []
    current = today
    while current <= end_date:
        if current.weekday() < 5:  # Mon-Fri
            am_booked = booked.get((current, "AM"), 0)
            pm_booked = booked.get((current, "PM"), 0)
            slots.append({
                "date": current,
                "am_available": am_booked < lab.capacity,
                "pm_available": pm_booked < lab.capacity,
            })
        current += timedelta(days=1)

    return {
        "lab_id": lab.id,
        "lab_name": lab.name,
        "slots": slots,
    }
