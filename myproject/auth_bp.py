from flask import Blueprint, jsonify, g, request, current_app
from myproject.models import User, GameSession
from datetime import datetime, timedelta
from .auth_utils import require_auth
from .extensions import db, migrate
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

@auth_bp.post("/admin/sessions")
@require_auth
def create_session():
    user_id= g.current_user_id
    user = User.query.get(user_id)
    if user is None:
        body = {"error": {
            "code": "unauthorized",
            "message": "Authentication credentials missing or invalid."
        }}
        return jsonify(body), 401
                       
    if user.role != "admin":
        body = {"error": {
            "code": "forbidden",
            "message": "You do not have access to this feature"
        }}
        return jsonify(body), 403
    
    data = request.get_json() or {}
    if not "player_name" in data:
        body = {"error": {
            "code": "validation_error",
            "message":"Invalid request",
            "details": {
                "missing": "player_name",
        }}}

        return jsonify(body), 400
    player_name = data["player_name"]
    game_name = data.get("game_name")
    score = data.get("score")

    session = GameSession(player_name=player_name, user_id=user_id, game_name=game_name, score=score)
    db.session.add(session)
    db.session.commit()

    return jsonify({
    "id": session.id,
    "player_name": session.player_name,
    "game_name": session.game_name,
    "score": session.score,
    "started_at": session.started_at.isoformat(),
    "status": session.status,
}), 201

@auth_bp.delete("/admin/sessions/<int:session_id>")
@require_auth
def delete_session(session_id):
    user_id = g.current_user_id
    user = User.query.get(user_id)
    
    if user is None:
        body = {"error": {
            "code": "unauthorized",
            "message": "Authentication credentials invalid or missing"
        }}
        return jsonify(body), 401
    
    if user.role != "admin":
        body = {"error": {
            "code":"forbidden",
            "message":"Admin access only"
        }}
        return jsonify(body), 403
    
    game_session = GameSession.query.get(session_id)
    if game_session is None:
        body = {"error": {
            "code": "not_found",
            "message":"Game session does not exist"
        }}
        return jsonify(body), 404
    if user_id != game_session.user_id:
        body = {"error": {
            "code": "forbidden",
            "message": "You do not have access to this feature"
        }}
        return jsonify(body), 403
    
    db.session.delete(game_session)
    db.session.commit()

    return jsonify({"message": "deleted"}), 200

@auth_bp.get("/sessions")
@require_auth
def show_sessions():
    user_id = g.current_user_id
    user = User.query.get(user_id)
    if user is None:
        body = {"error": {
            "code": "unauthorized",
            "message": "Authentication credentials missing or invalid"
        }}
        return jsonify(body), 401
    page_raw = request.args.get("page", "1")
    per_page_raw = request.args.get("per_page","10")
    try:
        page= int(page_raw)
        per_page = int(per_page_raw)
    except ValueError:
        body = {"error": {
            "code": "validation_error",
            "message": "page and per page must be integers"
        }}
        return jsonify(body), 400

    if  1 > page or 1 > per_page or per_page > 50:
        body = {"error": {
                "code": "validation_error",
                "message": "page and per_page must be positive integers (per_page max 50)"
        }}
        return jsonify(body), 400
    
    base_query = GameSession.query.filter_by(user_id=user_id)
    total = base_query.count()
    if total == 0:
        pages = 0
    else: pages = (total + per_page -1) // per_page

    offset = (page - 1) * per_page
    page_items = (
        base_query.order_by(GameSession.id).limit(per_page).offset(offset).all()
    )
    result = []
    for s in page_items:
        result.append({
        "id": s.id,
        "player_name": s.player_name,
        "game_name": s.game_name,
        "score": s.score,
        "started_at": s.started_at.isoformat(),
        "status": s.status,
    })
    return jsonify({"sessions": result,
                    "page":page,
                    "per_page":per_page,
                    "total": total,
                    "pages":pages,
                    }), 200

@auth_bp.get("/sessions/<int:session_id>")
@require_auth
def show_single_session(session_id):
    user_id = g.current_user_id
    game_session = GameSession.query.get(session_id)
    if game_session is None:
        body = {"error": {
            "code": "not_found",
            "message": "Game session not found"
        }}
        return jsonify(body), 404
    if user_id != game_session.user_id:
            body = {"error": {
                "code": "forbidden",
                "message": "You do not have access to this session"
            }}
            return jsonify(body), 403
    return jsonify({"session": {
        "id": game_session.id, 
        "player_name": game_session.player_name,
        "game_name": game_session.game_name,
        "score": game_session.score,
        "started_at": game_session.started_at.isoformat(),
        "status": game_session.status
    }
    }), 200

@auth_bp.patch("/admin/sessions/<int:session_id>")
@require_auth
def patch_session(session_id):
    user_id = g.current_user_id
    user= User.query.get(user_id)
    
    if user is None:
        body = {"error": {
            "code": "unauthorized",
            "message": "Authorization credentials missing or invalid"
        }}
        return jsonify(body), 401
    
    if user.role != "admin":
        body = {"error": {
            "code": "forbidden",
            "message": "Admin Access only"
        }}
        return jsonify(body), 403
    
    game_session = GameSession.query.get(session_id)
    
    if game_session is None:
        body = {"error": {
            "code": "not_found",
            "message": "Game session not found"
        }}
        return jsonify(body), 404
   
    if user_id != game_session.user_id:
        body = {"error": {
            "code":"forbidden",
            "message": "You do not have access to this game session"
        }}
        return jsonify(body), 403
    
    data = request.get_json()
    
    if not isinstance(data, dict):
        return jsonify(body), 400
    
    allowed_fields = ["player_name", "game_name", "score", "status"]
    for field in allowed_fields:
        if field in data:
            setattr(game_session, field, data[field])
    
    db.session.add(game_session)
    db.session.commit()

    return jsonify({"session": {
        "id": game_session.id, 
        "player_name": game_session.player_name,
        "game_name": game_session.game_name,
        "score": game_session.score,
        "started_at": game_session.started_at.isoformat(),
        "status": game_session.status
    }
    }), 200