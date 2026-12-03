import os
from dotenv import load_dotenv

load_dotenv()

class Config():
    DEBUG = False
    SQLALCHEMY_DATABASE_URI= os.getenv("DATABASE_URL")
    JWT_SECRET = os.getenv("JWT_SECRET")
    X_INTERNAL_TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN")
    JWT_LIFETIME_MINUTES = int(os.getenv("JWT_LIFETIME_MINUTES",45))
    ENV_TEST = os.getenv("ENV_TEST")
class DevelopmentConfig(Config):
    DEBUG=True
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///dev.db")

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///test_db.db"

class ProductionConfig(Config):
    DEBUG=False
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}