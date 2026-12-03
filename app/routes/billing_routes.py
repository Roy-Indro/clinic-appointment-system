"""
Module 5 Routes: Billing (Create Bill with Discount Strategy, Pay via Factory + Adapter).
"""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from app.routes import get_service, login_required

billing_bp = Blueprint("billing", __name__)


@billing_bp.route("/billing", methods=["GET"])
@login_required
def billing_page():
    bills = get_service("billing").list_bills()
    appointments = get_service("appointment").list_appointments()
    return render_template("billing.html", bills=bills, appointments=appointments)


@billing_bp.route("/billing/create", methods=["POST"])
@login_required
def create_bill_form():
    try:
        get_service("billing").create_bill(
            appointment_id=int(request.form.get("appointment_id", 0)),
            base_amount=float(request.form.get("base_amount", 0)),
            discount_type=request.form.get("discount_type", "none"),
        )
        flash("Bill created successfully.", "success")
    except (ValueError, LookupError, TypeError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("billing.billing_page"))


@billing_bp.route("/billing/<int:bill_id>/pay", methods=["POST"])
@login_required
def pay_bill_form(bill_id: int):
    try:
        result = get_service("billing").pay_bill(
            bill_id=bill_id,
            payment_method=request.form.get("payment_method", "cash"),
        )
        flash(
            f"Bill #{bill_id} paid! Ref: {result['transaction_id']}",
            "success",
        )
    except (ValueError, LookupError, RuntimeError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("billing.billing_page"))


@billing_bp.route("/api/bills", methods=["GET"])
def api_list_bills():
    """
    List all clinic bills
    ---
    tags:
      - Billing
    responses:
      200:
        description: List of bills
    """
    return jsonify(get_service("billing").list_bills()), 200


@billing_bp.route("/api/bills", methods=["POST"])
def api_create_bill():
    """
    Create a bill using a Discount Strategy (none / student / senior)
    ---
    tags:
      - Billing
    parameters:
      - in: body
        name: bill
        required: true
        schema:
          type: object
          required:
            - appointment_id
            - base_amount
          properties:
            appointment_id:
              type: integer
              example: 1
            base_amount:
              type: number
              example: 1000
            discount_type:
              type: string
              enum: [none, student, senior]
              example: student
    responses:
      201:
        description: Bill created
      400:
        description: Invalid amount or discount type
      404:
        description: Appointment not found
    """
    data = request.get_json(silent=True) or {}
    try:
        bill = get_service("billing").create_bill(
            appointment_id=int(data.get("appointment_id", 0)),
            base_amount=float(data.get("base_amount", 0)),
            discount_type=data.get("discount_type", "none"),
        )
        return jsonify(bill), 201
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400


@billing_bp.route("/api/bills/<int:bill_id>/pay", methods=["POST"])
def api_pay_bill(bill_id: int):
    """
    Pay a bill via Factory (cash/card) and local Gateway Adapter
    ---
    tags:
      - Billing
    parameters:
      - in: path
        name: bill_id
        type: integer
        required: true
      - in: body
        name: payment
        required: true
        schema:
          type: object
          required:
            - payment_method
          properties:
            payment_method:
              type: string
              enum: [cash, card]
              example: card
    responses:
      200:
        description: Payment succeeded
      400:
        description: Invalid method or already paid
      404:
        description: Bill not found
      502:
        description: Payment gateway failure
    """
    data = request.get_json(silent=True) or {}
    try:
        result = get_service("billing").pay_bill(
            bill_id=bill_id,
            payment_method=data.get("payment_method", ""),
        )
        return jsonify(result), 200
    except LookupError as exc:
        return jsonify({"error": str(exc)}), 404
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 502
