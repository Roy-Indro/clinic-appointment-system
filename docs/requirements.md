# Requirements & User Stories — Clinic System

## 1. Functional Requirements (FR)
- **FR1 (Authentication):** The system shall allow Admin, Patient, and Doctor users to log in and log out using role, username, and password stored securely with password hashing.
- **FR2 (Patient Management):** The system shall allow adding new patients, viewing all patients, and editing existing patient details (name, age, phone).
- **FR3 (Doctor Management):** The system shall allow adding doctors, viewing doctor profiles, and updating each doctor's available time slots.
- **FR4 (Appointment Booking & Cancellation):** The system shall allow booking an appointment for a patient with a doctor at an available time slot, cancelling active appointments, and **preventing double booking** of the same doctor, date, and time slot.
- **FR5 (Billing & Local Payment):** The system shall generate bills with selectable discount rules (`none`, `student`, `senior`) and process payments via `cash` or `card` (using a local fake payment gateway).
- **FR6 (API Documentation):** The system shall expose interactive OpenAPI/Swagger documentation for all JSON endpoints at `/apidocs`.

## 2. Non-Functional Requirements (NFR)
- **NFR1 (Local Portability):** The app shall run 100% locally on `http://127.0.0.1:5000` with SQLite, requiring no paid cloud services or internet connection.
- **NFR2 (Maintainability):** The codebase shall follow a 3-layer architecture (`routes -> services -> database`) so new features can be added without modifying unrelated layers.
- **NFR3 (Testability & Coverage):** Core business logic shall be testable in isolation via `unittest.mock` with at least 70% automated test coverage measured by `pytest-cov`.
- **NFR4 (Security Basics):** Passwords shall be hashed using Werkzeug (`generate_password_hash`) and parameterized SQL queries shall be used to prevent SQL injection.
- **NFR5 (Usability):** Web pages shall render simple, responsive HTML forms usable in any standard browser and testable via headless Selenium.

## 3. User Stories (6 Core Stories)
1. **Admin Login:** *As a clinic admin*, I want to log in with my credentials so that I can manage patients, doctors, appointments, and bills securely.
2. **Manage Patients:** *As a clinic admin*, I want to add, view, and edit patient records so that patient contact information stays accurate.
3. **Set Doctor Schedule:** *As a clinic admin*, I want to add doctors and update their available time slots so that patients only book valid times.
4. **Book Without Double Booking:** *As a patient or admin*, I want to book an available doctor slot and be blocked if the slot is already taken so that two patients are never scheduled at the same time.
5. **Cancel Appointment:** *As a patient or admin*, I want to cancel an existing appointment so that the time slot becomes free for another patient.
6. **Create & Pay Bill:** *As a clinic admin*, I want to generate a bill with the right discount (none, student, or senior) and mark it paid via Cash or Card so that clinic payments are accurately recorded.
