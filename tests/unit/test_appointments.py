"""Unit tests for Module 4 (AppointmentService) with mocked DB."""

from unittest.mock import MagicMock
import pytest

from app.services.appointment_service import AppointmentService


def _mock_db_with_patient_and_doctor():
    mock_db = MagicMock()
    mock_db.get_patient_by_id.return_value = {"id": 1, "name": "Amina Rahman"}
    mock_db.get_doctor_by_id.return_value = {
        "id": 1,
        "name": "Dr. Tariq Hasan",
        "available_times": "09:00,10:00,11:00",
    }
    mock_db.get_active_appointment.return_value = None
    mock_db.add_appointment.return_value = 5
    return mock_db


def test_book_appointment_succeeds_when_slot_is_free():
    mock_db = _mock_db_with_patient_and_doctor()
    service = AppointmentService(mock_db)

    appt = service.book_appointment(1, 1, "2026-12-20", "10:00")

    assert appt["id"] == 5
    assert appt["status"] == "booked"
    mock_db.add_appointment.assert_called_once_with(
        patient_id=1,
        doctor_id=1,
        appointment_date="2026-12-20",
        time_slot="10:00",
    )


def test_book_appointment_prevents_double_booking():
    mock_db = _mock_db_with_patient_and_doctor()
    # Simulate an existing active appointment at the same doctor/date/slot
    mock_db.get_active_appointment.return_value = {"id": 1, "status": "booked"}
    service = AppointmentService(mock_db)

    with pytest.raises(ValueError, match="Double booking prevented"):
        service.book_appointment(1, 1, "2026-12-20", "10:00")

    mock_db.add_appointment.assert_not_called()


def test_book_appointment_rejects_unavailable_time_slot():
    mock_db = _mock_db_with_patient_and_doctor()
    service = AppointmentService(mock_db)

    with pytest.raises(ValueError, match="not in doctor's available times"):
        service.book_appointment(1, 1, "2026-12-20", "18:00")


def test_cancel_appointment_succeeds_and_raises_if_missing():
    mock_db = MagicMock()
    mock_db.cancel_appointment.side_effect = [True, False]
    service = AppointmentService(mock_db)

    result = service.cancel_appointment(5)
    assert result == {"id": 5, "status": "cancelled"}

    with pytest.raises(LookupError, match="not found or already cancelled"):
        service.cancel_appointment(5)
