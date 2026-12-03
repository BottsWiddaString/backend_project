from flask import g, request, current_app, jsonify
import jwt
from functools import wraps

def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        #internal_token = request.headers.get("X-Internal_Token")
        #expected_token = current_app.config["INTERNAL_SERVICE_TOKEN"]
        if auth_header is None:
            return jsonify({"error": "missing or invalid token"}), 401

        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != "Bearer":
            return jsonify({"error": "missing or invalid user token"}), 401

        token = parts[1]
        try: 
            payload = jwt.decode(token, current_app.config["JWT_SECRET"], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "expired user token"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "invalid user token"}), 401
        user_id = int(payload["sub"])
        g.current_user_id = user_id
        g.current_user_name = payload.get("username")
        g.current_user_role = payload.get("role")

        return fn(*args, **kwargs)
    return wrapper