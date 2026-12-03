"""
Module 3 Service: Doctors (Add, View, Set Available Times).
"""

from typing import Any, Dict, List, Optional


class DoctorService:
    """Handles doctor records and available time slots."""

    def __init__(self, db: Any) -> None:
        self.db = db

    def list_doctors(self) -> List[Dict[str, Any]]:
        return self.db.get_all_doctors()

    def get_doctor(self, doctor_id: int) -> Optional[Dict[str, Any]]:
        return self.db.get_doctor_by_id(doctor_id)

    def create_doctor(
        self, name: str, specialty: str, available_times: str
    ) -> Dict[str, Any]:
        name = (name or "").strip()
        specialty = (specialty or "").strip()
        cleaned_times = self._normalize_times(available_times)

        if not name:
            raise ValueError("Doctor name is required.")
        if not specialty:
            raise ValueError("Doctor specialty is required.")
        if not cleaned_times:
            raise ValueError("At least one available time slot is required.")

        doctor_id = self.db.add_doctor(
            name=name, specialty=specialty, available_times=cleaned_times
        )
        return {
            "id": doctor_id,
            "name": name,
            "specialty": specialty,
            "available_times": cleaned_times,
        }

    def set_available_times(
        self, doctor_id: int, available_times: str
    ) -> Dict[str, Any]:
        cleaned_times = self._normalize_times(available_times)
        if not cleaned_times:
            raise ValueError("At least one available time slot is required.")

        updated = self.db.update_doctor_times(
            doctor_id=doctor_id, available_times=cleaned_times
        )
        if not updated:
            raise LookupError(f"Doctor {doctor_id} not found.")
        return {"id": doctor_id, "available_times": cleaned_times}

    @staticmethod
    def _normalize_times(available_times: str) -> str:
        """Clean comma-separated times, e.g., ' 09:00 , 10:00 ' -> '09:00,10:00'."""
        parts = [t.strip() for t in (available_times or "").split(",") if t.strip()]
        return ",".join(parts)
