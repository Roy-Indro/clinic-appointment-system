"""
Module 4 Service: Appointments (Book, Cancel, No Double Booking).
"""

from typing import Any, Dict, List


class AppointmentService:
    """Manages appointment booking and cancellation rules."""

    def __init__(self, db: Any) -> None:
        self.db = db

    def list_appointments(self) -> List[Dict[str, Any]]:
        return self.db.get_all_appointments()

    def book_appointment(
        self,
        patient_id: int,
        doctor_id: int,
        appointment_date: str,
        time_slot: str,
    ) -> Dict[str, Any]:
        appointment_date = (appointment_date or "").strip()
        time_slot = (time_slot or "").strip()

        if not appointment_date or not time_slot:
            raise ValueError("Date and time slot are required.")

        # 1. Verify patient and doctor exist
        patient = self.db.get_patient_by_id(patient_id)
        if not patient:
            raise LookupError(f"Patient {patient_id} not found.")

        doctor = self.db.get_doctor_by_id(doctor_id)
        if not doctor:
            raise LookupError(f"Doctor {doctor_id} not found.")

        # 2. Verify time slot is in the doctor's available schedule
        allowed_slots = [
            s.strip() for s in doctor["available_times"].split(",") if s.strip()
        ]
        if time_slot not in allowed_slots:
            raise ValueError(
                f"Time slot {time_slot} is not in doctor's available times ({doctor['available_times']})."
            )

        # 3. Prevent double booking for the same doctor, date, and time slot
        existing = self.db.get_active_appointment(
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            time_slot=time_slot,
        )
        if existing:
            raise ValueError(
                f"Double booking prevented: Dr. {doctor['name']} is already booked on {appointment_date} at {time_slot}."
            )

        appt_id = self.db.add_appointment(
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            time_slot=time_slot,
        )
        return {
            "id": appt_id,
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_date": appointment_date,
            "time_slot": time_slot,
            "status": "booked",
        }

    def cancel_appointment(self, appointment_id: int) -> Dict[str, Any]:
        cancelled = self.db.cancel_appointment(appointment_id)
        if not cancelled:
            raise LookupError(
                f"Appointment {appointment_id} not found or already cancelled."
            )
        return {"id": appointment_id, "status": "cancelled"}
