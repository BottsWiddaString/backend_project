# myproject/auth_bp.py
from flask import Blueprint, jsonify, g, request, current_app
from myproject.models import User, GameSession
from datetime import datetime, timedelta
from .auth_utils import require_auth
from .extensions import db
import jwt

auth_bp = Blueprint("auth_bp", __name__)


@auth_bp.post("/login")
def login_user():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        body = {"error":{
            "code": "validation_error",
            "message": "Bad request",
            "details": {"missing": "username or password"}
        }}
        return jsonify(body), 400
    
    user = User.query.filter_by(username=username).first()
    if user is None or not user.check_password(password):
        body = {"error": {
            "code": "unauthorized",
            "message": "invalid username or password"
        }}
        return jsonify(body), 401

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




@auth_bp.get("/me")
@require_auth
def get_me():
    user_id = g.current_user_id
    user = User.query.get(user_id)
    if user is None:
        body = {"error": {
            "code": "unauthorized",
            "message": "Authentication credentials missing or invalid"
        }}
        return jsonify(body), 401
    return jsonify({"id": user.id, "username": user.username, "role": user.role, "created_at": user.created_at})


@auth_bp.patch("/me")
@require_auth
def patch_me():
    user_id = g.current_user_id
    user = User.query.get(user_id)
    if user is None:
        body = {"error": {
            "code": "unauthorized",
            "message": "Authentication credentials missing or invalid"
        }}
        return jsonify(body), 401
    data = request.get_json() or {}

    if "username" in data:
        user.username = data["username"]
        db.session.commit()
        return jsonify({ 
            "id": user.id,
            "username": user.username,
            "role": user.role,
            "created_at": user.created_at,
        })

    
@auth_bp.get("/admin/users")
@require_auth
def show_users():
    user_id= g.current_user_id
    user = User.query.get(user_id)
    if user is None:
        body = {"error": {
            "code": "unauthorized",
            "message": "Authentication credentials missing or invalid"
        }}
        return jsonify(body), 401
    
    if user.role != "admin":
        body = {"error": {
            "code": "forbidden",
            "message": "You do not have access to this feature"
        }}
        return jsonify(body), 403
    results = []
    users = User.query.all()
    for u in users:
        results.append({
            "user_id": u.id,
            "username": u.username,
            "role": u.role,
            "created_at": u.created_at,
       })
    return jsonify({"users": results}), 200