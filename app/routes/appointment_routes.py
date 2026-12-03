"""
Module 4 Routes: Appointments (Book, Cancel, No Double Booking).
"""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from app.routes import get_service, login_required

appointment_bp = Blueprint("appointments", __name__)


@appointment_bp.route("/appointments", methods=["GET"])
@login_required
def appointments_page():
    appointments = get_service("appointment").list_appointments()
    patients = get_service("patient").list_patients()
    doctors = get_service("doctor").list_doctors()
    return render_template(
        "appointments.html",
        appointments=appointments,
        patients=patients,
        doctors=doctors,
    )


@appointment_bp.route("/appointments/book", methods=["POST"])
@login_required
def book_appointment_form():
    try:
        get_service("appointment").book_appointment(
            patient_id=int(request.form.get("patient_id", 0)),
            doctor_id=int(request.form.get("doctor_id", 0)),
            appointment_date=request.form.get("appointment_date", ""),
            time_slot=request.form.get("time_slot", ""),
        )
        flash("Appointment booked successfully.", "success")
    except (ValueError, LookupError, TypeError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("appointments.appointments_page"))


@appointment_bp.route("/appointments/<int:appointment_id>/cancel", methods=["POST"])
@login_required
def cancel_appointment_form(appointment_id: int):
    try:
        get_service("appointment").cancel_appointment(appointment_id)
        flash("Appointment cancelled successfully.", "success")
    except LookupError as exc:
        flash(str(exc), "error")
    return redirect(url_for("appointments.appointments_page"))


@appointment_bp.route("/api/appointments", methods=["GET"])
def api_list_appointments():
    """
    List all appointments
    ---
    tags:
      - Appointments
    responses:
      200:
        description: List of appointments
    """
    return jsonify(get_service("appointment").list_appointments()), 200


@appointment_bp.route("/api/appointments", methods=["POST"])
def api_book_appointment():
    """
    Book an appointment (prevents double booking)
    ---
    tags:
      - Appointments
    parameters:
      - in: body
        name: appointment
        required: true
        schema:
          type: object
          required:
            - patient_id
            - doctor_id
            - appointment_date
            - time_slot
          properties:
            patient_id:
              type: integer
              example: 1
            doctor_id:
              type: integer
              example: 1
            appointment_date:
              type: string
              example: "2026-12-15"
            time_slot:
              type: string
              example: "09:00"
    responses:
      201:
        description: Appointment booked
      400:
        description: Validation error or double booking conflict
      404:
        description: Patient or doctor not found
    """
    data = request.get_json(silent=True) or {}
    try:
        appt = get_service("appointment").book_appointment(
            patient_id=int(data.get("patient_id", 0)),
            doctor_id=int(data.get("doctor_id", 0)),
            appointment_date=data.get("appointment_date", ""),
            time_slot=data.get("time_slot", ""),
        )
        return jsonify(appt), 201
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400


@appointment_bp.route("/api/appointments/<int:appointment_id>/cancel", methods=["POST"])
def api_cancel_appointment(appointment_id: int):
    """
    Cancel an active appointment
    ---
    tags:
      - Appointments
    parameters:
      - in: path
        name: appointment_id
        type: integer
        required: true
    responses:
      200:
        description: Appointment cancelled
      404:
        description: Appointment not found or already cancelled
    """
    try:
        result = get_service("appointment").cancel_appointment(appointment_id)
        return jsonify(result), 200
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404
