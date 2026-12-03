"""
Integration tests for Flask routes (HTML + JSON API + Swagger /apidocs)
and the real SQLite database using a temporary database file.
"""

import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    db_file = str(tmp_path / "test_clinic.db")
    app = create_app(db_path=db_file, auto_seed=True)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_swagger_apidocs_endpoint_loads(client):
    res = client.get("/apidocs/")
    assert res.status_code == 200
    assert b"swagger" in res.data.lower()


def test_api_login_and_full_clinic_flow(client):
    # 1. Login via API
    bad_login = client.post(
        "/api/login", json={"username": "admin", "password": "wrong"}
    )
    assert bad_login.status_code == 401

    ok_login = client.post(
        "/api/login", json={"username": "admin", "password": "admin123"}
    )
    assert ok_login.status_code == 200
    assert ok_login.get_json()["user"]["role"] == "admin"

    # 2. Patients API: list, create, edit
    patients = client.get("/api/patients").get_json()
    assert len(patients) == 1

    created_p = client.post(
        "/api/patients",
        json={"name": "Karim Mia", "age": 40, "phone": "01811-222333"},
    )
    assert created_p.status_code == 201
    p_id = created_p.get_json()["id"]

    edited_p = client.put(
        f"/api/patients/{p_id}",
        json={"name": "Karim Mia", "age": 41, "phone": "01811-999999"},
    )
    assert edited_p.status_code == 200
    assert edited_p.get_json()["age"] == 41

    # 3. Doctors API: list, create, update times
    doctors = client.get("/api/doctors").get_json()
    assert len(doctors) == 2

    created_d = client.post(
        "/api/doctors",
        json={
            "name": "Dr. Salma Begum",
            "specialty": "Pediatrics",
            "available_times": "10:00,11:00",
        },
    )
    assert created_d.status_code == 201
    d_id = created_d.get_json()["id"]

    updated_times = client.put(
        f"/api/doctors/{d_id}/times",
        json={"available_times": "10:00,11:00,12:00"},
    )
    assert updated_times.status_code == 200

    # 4. Appointments API: book, prevent double booking, cancel
    appt = client.post(
        "/api/appointments",
        json={
            "patient_id": p_id,
            "doctor_id": d_id,
            "appointment_date": "2026-12-22",
            "time_slot": "10:00",
        },
    )
    assert appt.status_code == 201
    appt_id = appt.get_json()["id"]

    double_book = client.post(
        "/api/appointments",
        json={
            "patient_id": 1,
            "doctor_id": d_id,
            "appointment_date": "2026-12-22",
            "time_slot": "10:00",
        },
    )
    assert double_book.status_code == 400
    assert "Double booking" in double_book.get_json()["error"]

    # 5. Billing API: create with senior discount + pay with card
    bill = client.post(
        "/api/bills",
        json={
            "appointment_id": appt_id,
            "base_amount": 1000,
            "discount_type": "senior",
        },
    )
    assert bill.status_code == 201
    assert bill.get_json()["final_amount"] == 800.0
    bill_id = bill.get_json()["id"]

    paid = client.post(
        f"/api/bills/{bill_id}/pay", json={"payment_method": "card"}
    )
    assert paid.status_code == 200
    assert paid.get_json()["status"] == "paid"
    assert paid.get_json()["transaction_id"].startswith("EXT-BILL")

    # Cancel appointment afterwards
    cancelled = client.post(f"/api/appointments/{appt_id}/cancel")
    assert cancelled.status_code == 200
    assert cancelled.get_json()["status"] == "cancelled"


def test_html_pages_and_forms_flow(client):
    # Unauthenticated redirect
    assert client.get("/dashboard").status_code == 302

    # HTML login
    res = client.post(
        "/login",
        data={"username": "admin", "password": "admin123"},
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Dashboard" in res.data

    # Visit all module pages
    for path in ["/patients", "/doctors", "/appointments", "/billing"]:
        page = client.get(path)
        assert page.status_code == 200

    # Submit patient add, doctor add, appointment book, bill create + pay
    res = client.post(
        "/patients/add",
        data={"name": "Nabila", "age": "24", "phone": "01911-000111"},
        follow_redirects=True,
    )
    assert b"Patient added successfully" in res.data

    res = client.post(
        "/doctors/add",
        data={
            "name": "Dr. Fahim",
            "specialty": "ENT",
            "available_times": "09:00,10:00",
        },
        follow_redirects=True,
    )
    assert b"Doctor added successfully" in res.data

    res = client.post(
        "/appointments/book",
        data={
            "patient_id": "1",
            "doctor_id": "1",
            "appointment_date": "2026-12-25",
            "time_slot": "09:00",
        },
        follow_redirects=True,
    )
    assert b"Appointment booked successfully" in res.data

    res = client.post(
        "/billing/create",
        data={
            "appointment_id": "1",
            "base_amount": "500",
            "discount_type": "student",
        },
        follow_redirects=True,
    )
    assert b"Bill created successfully" in res.data

    res = client.post(
        "/billing/1/pay",
        data={"payment_method": "cash"},
        follow_redirects=True,
    )
    assert b"Bill #1 paid!" in res.data

    # Logout
    res = client.get("/logout", follow_redirects=True)
    assert b"Clinic Login" in res.data
