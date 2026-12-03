"""
Flask Application Factory for the Clinic System.

Wires together:
- SQLite Database (created and seeded automatically on first run)
- Services layer (`routes -> services -> database`)
- 5 Flask Blueprints (HTML pages + JSON API)
- Flasgger (Swagger/OpenAPI docs served at /apidocs)
"""

from flask import Flask
from flasgger import Swagger

from app.database import Database
from app.patterns.payment_adapter import FakePaymentGatewayAdapter
from app.services.appointment_service import AppointmentService
from app.services.auth_service import AuthService
from app.services.billing_service import BillingService
from app.services.doctor_service import DoctorService
from app.services.patient_service import PatientService
from seed import seed_database


def create_app(db_path: str = "clinic.db", auto_seed: bool = True) -> Flask:
    """Create and configure the Flask app instance."""
    app = Flask(__name__)
    app.secret_key = "ruet-cse-3206-simple-clinic-secret"

    # Initialize SQLite database and demo seed data
    db = Database(db_path=db_path)
    db.init_db()
    if auto_seed:
        seed_database(db)

    # Wire services (Dependency Injection makes testing easy)
    gateway = FakePaymentGatewayAdapter()
    app.extensions["db"] = db
    app.extensions["services"] = {
        "auth": AuthService(db),
        "patient": PatientService(db),
        "doctor": DoctorService(db),
        "appointment": AppointmentService(db),
        "billing": BillingService(db, payment_gateway=gateway),
    }

    # Configure Swagger / OpenAPI docs at http://127.0.0.1:5000/apidocs
    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "Clinic System API",
            "description": (
                "REST API for RUET CSE 3206 Clinic System "
                "(Login, Patients, Doctors, Appointments, Billing)."
            ),
            "version": "1.0.0",
        },
    }
    Swagger(app, template=swagger_template)

    # Register all 5 module blueprints
    from app.routes.appointment_routes import appointment_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.billing_routes import billing_bp
    from app.routes.doctor_routes import doctor_bp
    from app.routes.patient_routes import patient_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(appointment_bp)
    app.register_blueprint(billing_bp)

    return app
