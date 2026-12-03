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

    def check_password(self, candidate_password: str) -> bool:
        stored_password_hash = self.password_hash
        return check_password_hash(stored_password_hash,candidate_password)
    