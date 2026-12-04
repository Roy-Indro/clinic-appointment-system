"""
Module 2 Service: Patients (Add, View, Edit).
"""

from typing import Any, Dict, List, Optional


class PatientService:
    """Handles patient validation and operations."""

    def __init__(self, db: Any) -> None:
        self.db = db

    def list_patients(self, query: str = "") -> List[Dict[str, Any]]:
        cleaned = (query or "").strip()
        if cleaned:
            return self.db.search_patients(cleaned)
        return self.db.get_all_patients()

    def get_patient(self, patient_id: int) -> Optional[Dict[str, Any]]:
        return self.db.get_patient_by_id(patient_id)

    def create_patient(self, name: str, age: int, phone: str) -> Dict[str, Any]:
        name = (name or "").strip()
        phone = (phone or "").strip()
        if not name:
            raise ValueError("Patient name is required.")
        if age is None or int(age) <= 0:
            raise ValueError("Patient age must be a positive number.")
        if not phone:
            raise ValueError("Patient phone is required.")

        patient_id = self.db.add_patient(name=name, age=int(age), phone=phone)
        return {"id": patient_id, "name": name, "age": int(age), "phone": phone}

    def edit_patient(
        self, patient_id: int, name: str, age: int, phone: str
    ) -> Dict[str, Any]:
        name = (name or "").strip()
        phone = (phone or "").strip()
        if not name:
            raise ValueError("Patient name is required.")
        if age is None or int(age) <= 0:
            raise ValueError("Patient age must be a positive number.")
        if not phone:
            raise ValueError("Patient phone is required.")

        updated = self.db.update_patient(
            patient_id=patient_id, name=name, age=int(age), phone=phone
        )
        if not updated:
            raise LookupError(f"Patient {patient_id} not found.")
        return {"id": patient_id, "name": name, "age": int(age), "phone": phone}
