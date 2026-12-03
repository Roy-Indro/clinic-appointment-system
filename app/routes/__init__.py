"""Flask route blueprints package (`routes -> services -> database`)."""

from functools import wraps
from flask import current_app, redirect, session, url_for


def get_service(name: str):
    """Fetch a registered service from the active Flask app."""
    return current_app.extensions["services"][name]


def login_required(view_func):
    """Simple session guard for HTML pages."""

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("auth.login_page"))
        return view_func(*args, **kwargs)

    return wrapped
