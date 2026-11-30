# myproject/routes.py
from flask import Blueprint, jsonify


session_bp = Blueprint("game_sessions", __name__)

@session_bp.get("/health")
def get_health():
    return jsonify({"service": "game_sessions", "status":"ok"}), 200