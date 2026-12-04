from .extensions import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__= "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.Text, unique=True, nullable=False)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, default="user")
    created_at = db.Column(db.DateTime, default= datetime.utcnow)
    game_sessions = db.relationship("GameSession", back_populates="owner")
    
    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, candidate_password: str) -> bool:
        stored_password_hash = self.password_hash
        return check_password_hash(stored_password_hash,candidate_password)


class GameSession(db.Model):
    __tablename__ = "game_sessions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    player_name = db.Column(db.String, nullable=False)
    game_name = db.Column(db.String, default="checkers")
    score = db.Column(db.Integer)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Text, default="in progress")
    owner = db.relationship("User", back_populates="game_sessions")