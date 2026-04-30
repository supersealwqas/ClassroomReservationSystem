from datetime import date, timedelta

from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func

from ..models.reservation import Reservation
from ..models.lab import Lab
from ..exceptions import not_found, forbidden, conflict, bad_request


def create_reservation(db: Session, student_id: int, lab_id: int, reserve_date: date, time_slot: str) -> Reservation:
    # Validate date is a weekday
    if reserve_date.weekday() >= 5:
        raise bad_request("只能预约周一至周五")

    # Validate date range
    today = date.today()
    if reserve_date < today:
        raise bad_request("不能预约过去的日期")
    if reserve_date > today + timedelta(days=7):
        raise bad_request("只能预约未来7天内的机房")

    # Validate lab exists
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise not_found("机房不存在")

    # Check for duplicate reservation (same lab + same time slot)
    existing = (
        db.query(Reservation)
        .filter(
            Reservation.student_id == student_id,
            Reservation.lab_id == lab_id,
            Reservation.reserve_date == reserve_date,
            Reservation.time_slot == time_slot,
            Reservation.status.in_(["pending", "approved"]),
        )
        .first()
    )
    if existing:
        raise conflict("您已预约了该机房的同一时段")

    # Check: student can only book one lab per time slot
    existing_any_lab = (
        db.query(Reservation)
        .filter(
            Reservation.student_id == student_id,
            Reservation.reserve_date == reserve_date,
            Reservation.time_slot == time_slot,
            Reservation.status.in_(["pending", "approved"]),
        )
        .first()
    )
    if existing_any_lab:
        raise conflict("同一时间段只能预约一个机房")

    # Check capacity
    current_count = (
        db.query(func.count(Reservation.id))
        .filter(
            Reservation.lab_id == lab_id,
            Reservation.reserve_date == reserve_date,
            Reservation.time_slot == time_slot,
            Reservation.status.in_(["pending", "approved"]),
        )
        .scalar()
    )
    if current_count >= lab.capacity:
        raise conflict("该时段机房已满")

    reservation = Reservation(
        student_id=student_id,
        lab_id=lab_id,
        reserve_date=reserve_date,
        time_slot=time_slot,
        status="pending",
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation


def cancel_reservation(db: Session, reservation_id: int, student_id: int) -> Reservation:
    reservation = (
        db.query(Reservation)
        .options(joinedload(Reservation.student), joinedload(Reservation.lab), joinedload(Reservation.reviewer))
        .filter(Reservation.id == reservation_id)
        .first()
    )
    if not reservation:
        raise not_found("预约不存在")
    if reservation.student_id != student_id:
        raise forbidden("只能取消自己的预约")
    if reservation.status not in ("pending",):
        raise bad_request("只能取消待审核的预约")

    reservation.status = "cancelled"
    db.commit()
    db.refresh(reservation)
    return reservation


def approve_reservation(db: Session, reservation_id: int, teacher_id: int, comment: str | None = None) -> Reservation:
    reservation = (
        db.query(Reservation)
        .options(joinedload(Reservation.student), joinedload(Reservation.lab), joinedload(Reservation.reviewer))
        .filter(Reservation.id == reservation_id)
        .first()
    )
    if not reservation:
        raise not_found("预约不存在")
    if reservation.status != "pending":
        raise bad_request("只能审核待审核的预约")

    reservation.status = "approved"
    reservation.reviewer_id = teacher_id
    reservation.review_comment = comment
    db.commit()
    db.refresh(reservation)
    return reservation


def reject_reservation(db: Session, reservation_id: int, teacher_id: int, comment: str | None = None) -> Reservation:
    reservation = (
        db.query(Reservation)
        .options(joinedload(Reservation.student), joinedload(Reservation.lab), joinedload(Reservation.reviewer))
        .filter(Reservation.id == reservation_id)
        .first()
    )
    if not reservation:
        raise not_found("预约不存在")
    if reservation.status != "pending":
        raise bad_request("只能审核待审核的预约")

    reservation.status = "rejected"
    reservation.reviewer_id = teacher_id
    reservation.review_comment = comment
    db.commit()
    db.refresh(reservation)
    return reservation


def list_reservations(
    db: Session,
    user_id: int,
    role: str,
    status: str | None = None,
    lab_id: int | None = None,
) -> list[Reservation]:
    query = db.query(Reservation).options(
        joinedload(Reservation.student),
        joinedload(Reservation.lab),
        joinedload(Reservation.reviewer),
    )

    if role == "student":
        query = query.filter(Reservation.student_id == user_id)

    if status:
        query = query.filter(Reservation.status == status)
    if lab_id:
        query = query.filter(Reservation.lab_id == lab_id)

    return query.order_by(Reservation.created_at.desc()).all()


def get_reservation(db: Session, reservation_id: int, user_id: int, role: str) -> Reservation:
    reservation = (
        db.query(Reservation)
        .options(joinedload(Reservation.student), joinedload(Reservation.lab), joinedload(Reservation.reviewer))
        .filter(Reservation.id == reservation_id)
        .first()
    )
    if not reservation:
        raise not_found("预约不存在")
    if role == "student" and reservation.student_id != user_id:
        raise forbidden("无权查看此预约")
    return reservation


def clear_all_reservations(db: Session) -> int:
    count = db.query(Reservation).count()
    db.query(Reservation).delete()
    db.commit()
    return count


def delete_reservation(db: Session, reservation_id: int) -> None:
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise not_found("预约不存在")
    db.delete(reservation)
    db.commit()
