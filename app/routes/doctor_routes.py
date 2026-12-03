"""
Module 3 Routes: Doctors (Add, View, Set Available Times).
"""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from app.routes import get_service, login_required

doctor_bp = Blueprint("doctors", __name__)


@doctor_bp.route("/doctors", methods=["GET"])
@login_required
def doctors_page():
    doctors = get_service("doctor").list_doctors()
    return render_template("doctors.html", doctors=doctors)


@doctor_bp.route("/doctors/add", methods=["POST"])
@login_required
def add_doctor_form():
    try:
        get_service("doctor").create_doctor(
            name=request.form.get("name", ""),
            specialty=request.form.get("specialty", ""),
            available_times=request.form.get("available_times", ""),
        )
        flash("Doctor added successfully.", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("doctors.doctors_page"))


@doctor_bp.route("/doctors/<int:doctor_id>/times", methods=["POST"])
@login_required
def update_times_form(doctor_id: int):
    try:
        get_service("doctor").set_available_times(
            doctor_id=doctor_id,
            available_times=request.form.get("available_times", ""),
        )
        flash("Available times updated.", "success")
    except (ValueError, LookupError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("doctors.doctors_page"))


@doctor_bp.route("/api/doctors", methods=["GET"])
def api_list_doctors():
    """
    List all doctors and their available times
    ---
    tags:
      - Doctors
    responses:
      200:
        description: List of doctors
    """
    return jsonify(get_service("doctor").list_doctors()), 200


@doctor_bp.route("/api/doctors", methods=["POST"])
def api_create_doctor():
    """
    Add a new doctor
    ---
    tags:
      - Doctors
    parameters:
      - in: body
        name: doctor
        required: true
        schema:
          type: object
          required:
            - name
            - specialty
            - available_times
          properties:
            name:
              type: string
              example: Dr. Kamal Ahmed
            specialty:
              type: string
              example: Dermatology
            available_times:
              type: string
              example: 10:00,11:00,12:00
    responses:
      201:
        description: Doctor created
      400:
        description: Invalid input
    """
    data = request.get_json(silent=True) or {}
    try:
        doctor = get_service("doctor").create_doctor(
            name=data.get("name", ""),
            specialty=data.get("specialty", ""),
            available_times=data.get("available_times", ""),
        )
        return jsonify(doctor), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@doctor_bp.route("/api/doctors/<int:doctor_id>/times", methods=["PUT"])
def api_set_doctor_times(doctor_id: int):
    """
    Update a doctor's available time slots
    ---
    tags:
      - Doctors
    parameters:
      - in: path
        name: doctor_id
        type: integer
        required: true
      - in: body
        name: schedule
        required: true
        schema:
          type: object
          required:
            - available_times
          properties:
            available_times:
              type: string
              example: 09:00,11:00,15:00
    responses:
      200:
        description: Schedule updated
      400:
        description: Invalid input
      404:
        description: Doctor not found
    """
    data = request.get_json(silent=True) or {}
    try:
        result = get_service("doctor").set_available_times(
            doctor_id=doctor_id,
            available_times=data.get("available_times", ""),
        )
        return jsonify(result), 200
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
