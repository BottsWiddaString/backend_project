# myproject/__init__.py
from .config import config_by_name
from flask import Flask
from .extensions import db, migrate
from .routes import session_bp, main_bp
from .auth_bp import auth_bp
from myproject.models import User

def create_app(config_name="development"):
    app = Flask(__name__, instance_relative_config=True)
    config_class = config_by_name[config_name]
    app.config.from_object(config_class)
    app.register_blueprint(session_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    db.init_app(app)
    migrate.init_app(app, db)
    return app