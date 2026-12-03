"""Unit tests for Module 2 (PatientService) using unittest.mock for the database."""

from unittest.mock import MagicMock
import pytest

from app.services.patient_service import PatientService


def test_create_patient_calls_db_and_returns_record():
    mock_db = MagicMock()
    mock_db.add_patient.return_value = 10
    service = PatientService(mock_db)

    patient = service.create_patient("Rahim Uddin", 28, "01711-223344")

    assert patient == {
        "id": 10,
        "name": "Rahim Uddin",
        "age": 28,
        "phone": "01711-223344",
    }
    mock_db.add_patient.assert_called_once_with(
        name="Rahim Uddin", age=28, phone="01711-223344"
    )


def test_create_patient_rejects_invalid_inputs():
    service = PatientService(MagicMock())

    with pytest.raises(ValueError, match="name"):
        service.create_patient("  ", 25, "01711-000000")
    with pytest.raises(ValueError, match="age"):
        service.create_patient("Rahim", -5, "01711-000000")
    with pytest.raises(ValueError, match="phone"):
        service.create_patient("Rahim", 25, "")


def test_edit_patient_updates_existing_and_raises_for_missing():
    mock_db = MagicMock()
    mock_db.update_patient.side_effect = [True, False]
    service = PatientService(mock_db)

    updated = service.edit_patient(1, "Amina", 23, "01700-111222")
    assert updated["age"] == 23

    with pytest.raises(LookupError, match="not found"):
        service.edit_patient(999, "Amina", 23, "01700-111222")
