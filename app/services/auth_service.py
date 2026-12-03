"""
Module 1 Service: Authentication (Admin, Patient & Doctor Login).
"""

from typing import Any, Dict, Optional
from werkzeug.security import check_password_hash


class AuthService:
    """Verifies user credentials (and optional role) against the database."""

    def __init__(self, db: Any) -> None:
        self.db = db

    def authenticate(
        self, username: str, password: str, role: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Return a safe user dict (without password_hash) if credentials match,
        or None if invalid.
        """
        if not username or not password:
            return None

        user = self.db.get_user_by_username(username.strip())
        if not user:
            return None

        if role and user["role"] != role.strip().lower():
            return None

        if not check_password_hash(user["password_hash"], password):
            return None

        return {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"],
            "full_name": user["full_name"],
        }
