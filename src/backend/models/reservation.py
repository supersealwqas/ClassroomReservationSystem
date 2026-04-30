from datetime import datetime, date

from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey, Index, func
from sqlalchemy.orm import relationship

from ..database import Base


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    lab_id = Column(Integer, ForeignKey("labs.id"), nullable=False)
    reserve_date = Column(Date, nullable=False)
    time_slot = Column(String(5), nullable=False)  # AM, PM
    status = Column(String(20), nullable=False, default="pending")  # pending, approved, rejected, cancelled
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    review_comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    student = relationship("User", back_populates="reservations", foreign_keys=[student_id])
    reviewer = relationship("User", back_populates="reviewed_reservations", foreign_keys=[reviewer_id])
    lab = relationship("Lab", back_populates="reservations")

    __table_args__ = (
        Index("idx_lab_date_slot", "lab_id", "reserve_date", "time_slot"),
        Index("idx_student_status", "student_id", "status"),
    )
