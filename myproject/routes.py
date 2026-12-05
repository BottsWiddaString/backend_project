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
        body = {"error": {
            "code": "validation_error",
            "message": "username and password required"
        }}
        return jsonify(body), 400
    username = data["username"]
    password = data["password"]

    if not isinstance(username, str) or not isinstance(password, str):
        body = {"error": {
            "code": "validation_error",
            "message": "Username and password must be string"
        }}
        return jsonify(body), 400

    if len(username) < 5 or len(username) > 255:
        body = {"error": {
            "code": "validation_error",
            "message": "username must be between 5 and 255 characters"
        }}
        return jsonify(body), 400

    if len(password) < 6 or len(password) > 255:
        body = {"error": {
            "code": "validation_error",
            "message": "password must be between 6 and 255 characters"
        }}
        return jsonify({body}), 400

    user = User(username=username)
    user.set_password(password)
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        body = {"error": {
            "code": "integrity_error",
            "message": "A user with this username already exists"
        }}
        return jsonify(body), 409

    return jsonify({"id": user.id, "username": username, "status": "registered"}), 201