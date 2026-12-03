# myproject/routes.py
from flask import Blueprint, jsonify, request, current_app, g
from .models import User
from .extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timedelta
from myproject.auth_utils import require_auth
import jwt


session_bp = Blueprint("sessions", __name__)
main_bp = Blueprint("main", __name__)


@main_bp.get("/health")
def get_health():
    return jsonify({"service": "game_sessions", "status":"ok"}), 200


@main_bp.post("/register")
def register_user():
    data = request.get_json(silent=True)
    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "username and password are required"}), 400
    username = data["username"]
    password = data["password"]

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"error": "username and passwords must be strings"}), 400

    if len(username) < 5 or len(username) > 255:
        return jsonify({"error": "username must be between 5 and 255 characters."}), 400

    if len(password) < 6 or len(password) > 255:
        return jsonify({"error": "password must be between 6 and 255 characters."}), 400

    user = User(username=username)
    user.set_password(password)
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "A user with this username already exists."}), 409

    return jsonify({"id": user.id, "username": username, "status": "registered"}), 201