"""Unit tests for Module 3 (DoctorService) using unittest.mock for the database."""

from unittest.mock import MagicMock
import pytest

from app.services.doctor_service import DoctorService


def test_create_doctor_normalizes_available_times():
    mock_db = MagicMock()
    mock_db.add_doctor.return_value = 3
    service = DoctorService(mock_db)

    doctor = service.create_doctor(
        "Dr. Kamal", "Orthopedics", " 09:00 , 10:00 , 11:00 "
    )

    assert doctor["id"] == 3
    assert doctor["available_times"] == "09:00,10:00,11:00"
    mock_db.add_doctor.assert_called_once_with(
        name="Dr. Kamal",
        specialty="Orthopedics",
        available_times="09:00,10:00,11:00",
    )


def test_set_available_times_updates_schedule_and_handles_missing_doctor():
    mock_db = MagicMock()
    mock_db.update_doctor_times.side_effect = [True, False]
    service = DoctorService(mock_db)

    result = service.set_available_times(1, "14:00, 15:00")
    assert result == {"id": 1, "available_times": "14:00,15:00"}

    with pytest.raises(LookupError, match="not found"):
        service.set_available_times(404, "14:00")


def test_doctor_validation_rejects_empty_fields():
    service = DoctorService(MagicMock())

    with pytest.raises(ValueError, match="name"):
        service.create_doctor("", "Medicine", "09:00")
    with pytest.raises(ValueError, match="specialty"):
        service.create_doctor("Dr. X", "", "09:00")
    with pytest.raises(ValueError, match="time slot"):
        service.set_available_times(1, " , ")
