"""
Additional unit & API edge-case tests:
- Standalone /swagger.yml OpenAPI file endpoint
- Patient search filtering (mocked DB + SQLite)
- Cash payment negative amount validation
- 400 / 404 API error handling across all modules
"""

from unittest.mock import MagicMock
import pytest

from app import create_app
from app.patterns.payment_factory import CashPayment
from app.services.patient_service import PatientService


@pytest.fixture
def client(tmp_path):
    db_file = str(tmp_path / "edge_clinic.db")
    app = create_app(db_path=db_file, auto_seed=True)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_swagger_yaml_endpoint_returns_openapi_spec(client):
    res = client.get("/swagger.yml")
    assert res.status_code == 200
    assert b"Clinic System API" in res.data
    assert b'swagger: "2.0"' in res.data


def test_patient_search_service_uses_search_query():
    mock_db = MagicMock()
    mock_db.search_patients.return_value = [
        {"id": 1, "name": "Amina Rahman", "age": 22, "phone": "01711-000111"}
    ]
    service = PatientService(mock_db)

    results = service.list_patients(query="Amina")
    assert len(results) == 1
    mock_db.search_patients.assert_called_once_with("Amina")
    mock_db.get_all_patients.assert_not_called()


def test_patient_search_api_filters_by_name_and_phone(client):
    res_match = client.get("/api/patients?q=Amina")
    assert res_match.status_code == 200
    assert len(res_match.get_json()) == 1

    res_none = client.get("/api/patients?q=NonExistentPerson")
    assert res_none.status_code == 200
    assert res_none.get_json() == []


def test_cash_payment_rejects_non_positive_amount():
    result = CashPayment().pay(amount=0, bill_id=1)
    assert result["success"] is False
    assert result["transaction_id"] is None


def test_api_error_status_codes_for_missing_and_invalid_resources(client):
    # 400 invalid patient & 404 missing patient
    assert client.post("/api/patients", json={"name": "", "age": 0, "phone": ""}).status_code == 400
    assert client.put("/api/patients/999", json={"name": "X", "age": 20, "phone": "017"}).status_code == 404

    # 400 invalid doctor & 404 missing doctor
    assert client.post("/api/doctors", json={"name": "", "specialty": "", "available_times": ""}).status_code == 400
    assert client.put("/api/doctors/999/times", json={"available_times": "09:00"}).status_code == 404

    # 404 missing appointment cancel & 404 missing bill pay
    assert client.post("/api/appointments/999/cancel").status_code == 404
    assert client.post("/api/bills/999/pay", json={"payment_method": "cash"}).status_code == 404
    assert client.post("/api/bills", json={"appointment_id": 999, "base_amount": 500}).status_code == 404
    assert client.post("/api/bills", json={"appointment_id": 1, "base_amount": -10}).status_code == 400
