# myproject/__init__.py
from .config import config_by_name
from flask import Flask
from .extensions import db, migrate
from .main_bp import  main_bp
from .auth_bp import auth_bp
from .sessions_bp import sessions_bp
from myproject.models import User

def create_app(config_name="development"):
    app = Flask(__name__, instance_relative_config=True)
    config_class = config_by_name[config_name]
    app.config.from_object(config_class)
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(sessions_bp)
    db.init_app(app)
    migrate.init_app(app, db)
    @app.errorhandler(404)
    def handle_404(error):
        body = {
    "error": {
        "code": "not_found",
        "message": "Resource not found"
    }}
        return body, 404
    @app.errorhandler(400)
    def handle_400(error):
        body = {"error" : {"code": "validation_error",
                           "message": "invalid request"}}
        return body, 400
    @app.errorhandler(403)
    def handle_403(error):
        body = {"error": {"code": "forbidden",
                          "message": "You do not have access to this feature"}}
    @app.errorhandler(401)
    def handle_401(error):
        body = {"error":{
            "code": "unauthorized",
            "message": "Authentication credentials missing or invalid"
        }}
        return body, 401
    return app