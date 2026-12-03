# myproject/routes.py
from flask import Blueprint, jsonify, request, current_app
from .models import User
from .extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timedelta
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
    
    password_hash = generate_password_hash(password)
    user = User(username=username, password_hash=password_hash)
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "A user with this username already exists."}), 409

    return jsonify({"id": user.id, "username": username, "status": "registered"}), 201


@main_bp.post("/login")
def login_user():
    data = request.get_json(silent=True)
    username = data.get("username")
    password = data.get("password")
    user = User.query.filter_by(username=username).first()
    if user is None or not user.check_password(password):
        return jsonify({"error": "invalid username or password"}), 401

    lifetime_minutes = current_app.config["JWT_LIFETIME_MINUTES"]
    jwt_secret = current_app.config["JWT_SECRET"]
    payload = {
        "sub": str(user.id),
        "username": user.username,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(minutes=lifetime_minutes)
    }
    token =  jwt.encode(
        payload,
        jwt_secret,
        algorithm="HS256"
    )
    return jsonify({"access_token": token}), 200