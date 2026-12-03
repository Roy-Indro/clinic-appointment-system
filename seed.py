"""
Demo seed script for the Clinic System.

Seeds an empty database with:
- 1 admin account   (admin / admin123)
- 1 patient account (patient / patient123) + matching patient profile
- 1 doctor account  (doctor / doctor123)
- 2 doctors with available time slots

Safe to call repeatedly: if users already exist, it does nothing.
"""

from werkzeug.security import generate_password_hash

from app.database import Database


def seed_database(db: Database) -> bool:
    """Populate initial demo records if the database is empty."""
    db.init_db()
    if db.count_users() > 0:
        return False

    # 1 admin, 1 patient, and 1 doctor login account
    db.create_user(
        username="admin",
        password_hash=generate_password_hash("admin123"),
        role="admin",
        full_name="Clinic Admin",
    )
    db.create_user(
        username="patient",
        password_hash=generate_password_hash("patient123"),
        role="patient",
        full_name="Amina Rahman",
    )
    db.create_user(
        username="doctor",
        password_hash=generate_password_hash("doctor123"),
        role="doctor",
        full_name="Dr. Tariq Hasan",
    )

    # 1 demo patient record
    db.add_patient(name="Amina Rahman", age=22, phone="01711-000111")

    # 2 demo doctors with comma-separated available time slots
    db.add_doctor(
        name="Dr. Tariq Hasan",
        specialty="General Medicine",
        available_times="09:00,10:00,11:00",
    )
    db.add_doctor(
        name="Dr. Nusrat Jahan",
        specialty="Cardiology",
        available_times="14:00,15:00,16:00",
    )
    return True


if __name__ == "__main__":
    database = Database()
    created = seed_database(database)
    if created:
        print(
            "Seeded clinic.db with 1 admin, 1 patient, 1 doctor account, and 2 doctor schedules."
        )
    else:
        print("Database already has data; skipping seed.")
