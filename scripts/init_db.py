"""Initialize database: create tables and seed data."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from backend.database import Base, engine, SessionLocal
from backend.models.user import User
from backend.models.lab import Lab


def init_database():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully.")

    db = SessionLocal()
    try:
        # Seed labs
        existing_labs = db.query(Lab).count()
        if existing_labs == 0:
            print("Seeding lab data...")
            labs = [
                Lab(name="1号机房", capacity=20, description="最大容量20人"),
                Lab(name="2号机房", capacity=50, description="最大容量50人"),
                Lab(name="3号机房", capacity=100, description="最大容量100人"),
            ]
            db.add_all(labs)
            db.commit()
            print(f"Created {len(labs)} labs.")
        else:
            print(f"Labs already exist ({existing_labs}), skipping seed.")

        # Seed admin
        existing_admin = db.query(User).filter(User.username == "admin").first()
        if not existing_admin:
            print("Creating default admin account...")
            admin = User(
                username="admin",
                password="admin123",
                role="admin",
                name="系统管理员",
            )
            db.add(admin)
            db.commit()
            print("Admin account created (admin/admin123).")
        else:
            print("Admin account already exists, skipping.")

    finally:
        db.close()

    print("Database initialization complete!")


if __name__ == "__main__":
    init_database()
