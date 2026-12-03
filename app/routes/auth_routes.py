"""
Module 1 Routes: Login (Admin & Patient) and Dashboard.
"""

from flask import (
    Blueprint,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.routes import get_service, login_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
    if "user" in session:
        return redirect(url_for("auth.dashboard"))
    return redirect(url_for("auth.login_page"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        role = request.form.get("role", "") or None
        user = get_service("auth").authenticate(username, password, role=role)
        if user:
            session["user"] = user
            flash(f"Welcome, {user['full_name']} ({user['role']})!", "success")
            return redirect(url_for("auth.dashboard"))
        flash("Invalid username, password, or role.", "error")
    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login_page"))


@auth_bp.route("/dashboard")
@login_required
def dashboard():
    stats = {
        "patients": len(get_service("patient").list_patients()),
        "doctors": len(get_service("doctor").list_doctors()),
        "appointments": len(get_service("appointment").list_appointments()),
        "bills": len(get_service("billing").list_bills()),
    }
    return render_template("dashboard.html", user=session["user"], stats=stats)


@auth_bp.route("/api/login", methods=["POST"])
def api_login():
    """
    Authenticate an admin, patient, or doctor user
    ---
    tags:
      - Auth
    parameters:
      - in: body
        name: credentials
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: admin
            password:
              type: string
              example: admin123
            role:
              type: string
              enum: [admin, patient, doctor]
              example: admin
    responses:
      200:
        description: Login succeeded
      401:
        description: Invalid credentials
    """
    data = request.get_json(silent=True) or {}
    user = get_service("auth").authenticate(
        data.get("username", ""),
        data.get("password", ""),
        role=data.get("role"),
    )
    if not user:
        return jsonify({"error": "Invalid username, password, or role"}), 401
    session["user"] = user
    return jsonify({"message": "Login successful", "user": user}), 200
