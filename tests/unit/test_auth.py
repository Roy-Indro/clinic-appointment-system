"""Unit tests for Module 1 (AuthService) using unittest.mock for the database."""

from unittest.mock import MagicMock
from werkzeug.security import generate_password_hash

from app.services.auth_service import AuthService


def test_login_succeeds_for_valid_admin():
    mock_db = MagicMock()
    mock_db.get_user_by_username.return_value = {
        "id": 1,
        "username": "admin",
        "password_hash": generate_password_hash("admin123"),
        "role": "admin",
        "full_name": "Clinic Admin",
    }
    service = AuthService(mock_db)

    user = service.authenticate("admin", "admin123")

    assert user is not None
    assert user["role"] == "admin"
    assert "password_hash" not in user
    mock_db.get_user_by_username.assert_called_once_with("admin")


def test_login_fails_for_wrong_password():
    mock_db = MagicMock()
    mock_db.get_user_by_username.return_value = {
        "id": 2,
        "username": "patient",
        "password_hash": generate_password_hash("patient123"),
        "role": "patient",
        "full_name": "Amina Rahman",
    }
    service = AuthService(mock_db)

    assert service.authenticate("patient", "wrongpass") is None


def test_login_fails_when_user_not_found_or_empty():
    mock_db = MagicMock()
    mock_db.get_user_by_username.return_value = None
    service = AuthService(mock_db)

    assert service.authenticate("ghost", "1234") is None
    assert service.authenticate("", "1234") is None


def test_login_succeeds_for_doctor_and_rejects_mismatched_role():
    mock_db = MagicMock()
    mock_db.get_user_by_username.return_value = {
        "id": 3,
        "username": "doctor",
        "password_hash": generate_password_hash("doctor123"),
        "role": "doctor",
        "full_name": "Dr. Tariq Hasan",
    }
    service = AuthService(mock_db)

    doctor = service.authenticate("doctor", "doctor123", role="doctor")
    assert doctor is not None
    assert doctor["role"] == "doctor"

    # Selecting the wrong role on the login form must be rejected
    assert service.authenticate("doctor", "doctor123", role="admin") is None
