from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.orm import relationship

from ..database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # student, teacher, admin
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)

    reservations = relationship("Reservation", back_populates="student", foreign_keys="Reservation.student_id")
    reviewed_reservations = relationship("Reservation", back_populates="reviewer", foreign_keys="Reservation.reviewer_id")
