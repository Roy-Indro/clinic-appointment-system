"""
Module 2 Routes: Patients (Add, View, Edit).
"""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from app.routes import get_service, login_required

patient_bp = Blueprint("patients", __name__)


@patient_bp.route("/patients", methods=["GET"])
@login_required
def patients_page():
    query = request.args.get("q", "").strip()
    patients = get_service("patient").list_patients(query=query)
    return render_template("patients.html", patients=patients, query=query)


@patient_bp.route("/patients/add", methods=["POST"])
@login_required
def add_patient_form():
    try:
        get_service("patient").create_patient(
            name=request.form.get("name", ""),
            age=int(request.form.get("age", 0)),
            phone=request.form.get("phone", ""),
        )
        flash("Patient added successfully.", "success")
    except (ValueError, TypeError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("patients.patients_page"))


@patient_bp.route("/patients/<int:patient_id>/edit", methods=["POST"])
@login_required
def edit_patient_form(patient_id: int):
    try:
        get_service("patient").edit_patient(
            patient_id=patient_id,
            name=request.form.get("name", ""),
            age=int(request.form.get("age", 0)),
            phone=request.form.get("phone", ""),
        )
        flash("Patient updated successfully.", "success")
    except (ValueError, LookupError, TypeError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("patients.patients_page"))


@patient_bp.route("/api/patients", methods=["GET"])
def api_list_patients():
    """
    List or search patients
    ---
    tags:
      - Patients
    parameters:
      - in: query
        name: q
        type: string
        required: false
        description: Optional search term matching patient name or phone
    responses:
      200:
        description: List of patient records
    """
    query = request.args.get("q", "").strip()
    return jsonify(get_service("patient").list_patients(query=query)), 200


@patient_bp.route("/api/patients", methods=["POST"])
def api_create_patient():
    """
    Add a new patient
    ---
    tags:
      - Patients
    parameters:
      - in: body
        name: patient
        required: true
        schema:
          type: object
          required:
            - name
            - age
            - phone
          properties:
            name:
              type: string
              example: Rahim Uddin
            age:
              type: integer
              example: 30
            phone:
              type: string
              example: 01712-345678
    responses:
      201:
        description: Patient created
      400:
        description: Invalid input
    """
    data = request.get_json(silent=True) or {}
    try:
        patient = get_service("patient").create_patient(
            name=data.get("name", ""),
            age=data.get("age"),
            phone=data.get("phone", ""),
        )
        return jsonify(patient), 201
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400


@patient_bp.route("/api/patients/<int:patient_id>", methods=["PUT"])
def api_edit_patient(patient_id: int):
    """
    Edit an existing patient
    ---
    tags:
      - Patients
    parameters:
      - in: path
        name: patient_id
        type: integer
        required: true
      - in: body
        name: patient
        required: true
        schema:
          type: object
          properties:
            name:
              type: string
              example: Rahim Uddin
            age:
              type: integer
              example: 31
            phone:
              type: string
              example: 01712-999999
    responses:
      200:
        description: Patient updated
      400:
        description: Invalid input
      404:
        description: Patient not found
    """
    data = request.get_json(silent=True) or {}
    try:
        patient = get_service("patient").edit_patient(
            patient_id=patient_id,
            name=data.get("name", ""),
            age=data.get("age"),
            phone=data.get("phone", ""),
        )
        return jsonify(patient), 200
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400
