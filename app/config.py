import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# BASE_DIR = Path(__file__).resolve().parent.parent
# DEFAULT_SQLITE_PATH = os.getenv("SQLITE_DB_PATH", BASE_DIR / "mechlab.db")


# class Config:
#     SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
#     if not SQLALCHEMY_DATABASE_URI:
#         SQLALCHEMY_DATABASE_URI = (
#             f"sqlite:///{DEFAULT_SQLITE_PATH}"
#             if os.getenv("DB_DRIVER", "sqlite") == "sqlite"
#             else (
#                 f"mysql+pymysql://{os.getenv('DB_USER', 'root')}:"
#                 f"{os.getenv('DB_PASSWORD', '')}@"
#                 f"{os.getenv('DB_HOST', '127.0.0.1')}/"
#                 f"{os.getenv('DB_NAME', 'mechlab')}"
#             )
#         )

class Config:
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_HOST = os.getenv("DB_HOST")
    DB_NAME = os.getenv("DB_NAME")
    DB_PORT = os.getenv("DB_PORT", "3306")
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")
    
      




    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret")
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_MINUTES", 1440)) * 60
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
