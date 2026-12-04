"""
SQLite Database Layer for the Clinic System.

Layer role: `routes -> services -> database`
This file is the ONLY place that runs SQL queries. Keeping SQL here makes
the service layer easy to unit test using `unittest.mock`.
"""

from contextlib import contextmanager
import sqlite3
from typing import Any, Dict, Iterator, List, Optional


class Database:
    """Thin wrapper around SQLite for all 5 clinic modules."""

    def __init__(self, db_path: str = "clinic.db") -> None:
        self.db_path = db_path

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        """Open a SQLite connection, commit on success, and always close it."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def init_db(self) -> None:
        """Create all tables automatically if they do not exist yet."""
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('admin', 'patient', 'doctor')),
                    full_name TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    phone TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS doctors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    specialty TEXT NOT NULL,
                    available_times TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL,
                    doctor_id INTEGER NOT NULL,
                    appointment_date TEXT NOT NULL,
                    time_slot TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'booked'
                        CHECK(status IN ('booked', 'cancelled')),
                    FOREIGN KEY (patient_id) REFERENCES patients(id),
                    FOREIGN KEY (doctor_id) REFERENCES doctors(id)
                );

                CREATE TABLE IF NOT EXISTS bills (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    appointment_id INTEGER NOT NULL,
                    patient_id INTEGER NOT NULL,
                    base_amount REAL NOT NULL,
                    discount_type TEXT NOT NULL DEFAULT 'none',
                    final_amount REAL NOT NULL,
                    payment_method TEXT,
                    status TEXT NOT NULL DEFAULT 'unpaid'
                        CHECK(status IN ('unpaid', 'paid')),
                    transaction_id TEXT,
                    FOREIGN KEY (appointment_id) REFERENCES appointments(id),
                    FOREIGN KEY (patient_id) REFERENCES patients(id)
                );
                """
            )

    # ------------------------------------------------------------------
    # Module 1: Users / Auth
    # ------------------------------------------------------------------
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
            return dict(row) if row else None

    def create_user(
        self, username: str, password_hash: str, role: str, full_name: str
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO users (username, password_hash, role, full_name)
                VALUES (?, ?, ?, ?)
                """,
                (username, password_hash, role, full_name),
            )
            return int(cur.lastrowid)

    def count_users(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS total FROM users").fetchone()
            return int(row["total"])

    # ------------------------------------------------------------------
    # Module 2: Patients
    # ------------------------------------------------------------------
    def add_patient(self, name: str, age: int, phone: str) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO patients (name, age, phone) VALUES (?, ?, ?)",
                (name, age, phone),
            )
            return int(cur.lastrowid)

    def get_all_patients(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM patients ORDER BY id").fetchall()
            return [dict(r) for r in rows]

    def search_patients(self, query: str) -> List[Dict[str, Any]]:
        pattern = f"%{query}%"
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM patients
                WHERE LOWER(name) LIKE LOWER(?) OR phone LIKE ?
                ORDER BY id
                """,
                (pattern, pattern),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_patient_by_id(self, patient_id: int) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM patients WHERE id = ?", (patient_id,)
            ).fetchone()
            return dict(row) if row else None

    def update_patient(
        self, patient_id: int, name: str, age: int, phone: str
    ) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE patients SET name = ?, age = ?, phone = ? WHERE id = ?",
                (name, age, phone, patient_id),
            )
            return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Module 3: Doctors
    # ------------------------------------------------------------------
    def add_doctor(self, name: str, specialty: str, available_times: str) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO doctors (name, specialty, available_times)
                VALUES (?, ?, ?)
                """,
                (name, specialty, available_times),
            )
            return int(cur.lastrowid)

    def get_all_doctors(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
            return [dict(r) for r in rows]

    def get_doctor_by_id(self, doctor_id: int) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM doctors WHERE id = ?", (doctor_id,)
            ).fetchone()
            return dict(row) if row else None

    def update_doctor_times(self, doctor_id: int, available_times: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE doctors SET available_times = ? WHERE id = ?",
                (available_times, doctor_id),
            )
            return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Module 4: Appointments
    # ------------------------------------------------------------------
    def get_active_appointment(
        self, doctor_id: int, appointment_date: str, time_slot: str
    ) -> Optional[Dict[str, Any]]:
        """Check if a doctor already has a 'booked' appointment at this slot."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT * FROM appointments
                WHERE doctor_id = ?
                  AND appointment_date = ?
                  AND time_slot = ?
                  AND status = 'booked'
                """,
                (doctor_id, appointment_date, time_slot),
            ).fetchone()
            return dict(row) if row else None

    def add_appointment(
        self,
        patient_id: int,
        doctor_id: int,
        appointment_date: str,
        time_slot: str,
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO appointments (patient_id, doctor_id, appointment_date, time_slot, status)
                VALUES (?, ?, ?, ?, 'booked')
                """,
                (patient_id, doctor_id, appointment_date, time_slot),
            )
            return int(cur.lastrowid)

    def get_all_appointments(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT a.*, p.name AS patient_name, d.name AS doctor_name
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                JOIN doctors d ON a.doctor_id = d.id
                ORDER BY a.id DESC
                """
            ).fetchall()
            return [dict(r) for r in rows]

    def get_appointment_by_id(
        self, appointment_id: int
    ) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM appointments WHERE id = ?", (appointment_id,)
            ).fetchone()
            return dict(row) if row else None

    def cancel_appointment(self, appointment_id: int) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE appointments
                SET status = 'cancelled'
                WHERE id = ? AND status = 'booked'
                """,
                (appointment_id,),
            )
            return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Module 5: Billing
    # ------------------------------------------------------------------
    def add_bill(
        self,
        appointment_id: int,
        patient_id: int,
        base_amount: float,
        discount_type: str,
        final_amount: float,
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO bills (
                    appointment_id, patient_id, base_amount,
                    discount_type, final_amount, status
                )
                VALUES (?, ?, ?, ?, ?, 'unpaid')
                """,
                (appointment_id, patient_id, base_amount, discount_type, final_amount),
            )
            return int(cur.lastrowid)

    def get_all_bills(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT b.*, p.name AS patient_name
                FROM bills b
                JOIN patients p ON b.patient_id = p.id
                ORDER BY b.id DESC
                """
            ).fetchall()
            return [dict(r) for r in rows]

    def get_bill_by_id(self, bill_id: int) -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM bills WHERE id = ?", (bill_id,)
            ).fetchone()
            return dict(row) if row else None

    def mark_bill_paid(
        self, bill_id: int, payment_method: str, transaction_id: str
    ) -> bool:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE bills
                SET status = 'paid', payment_method = ?, transaction_id = ?
                WHERE id = ? AND status = 'unpaid'
                """,
                (payment_method, transaction_id, bill_id),
            )
            return cur.rowcount > 0
