from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from sqlalchemy.exc import OperationalError, ProgrammingError

from app.config import Config
from app.extensions import db, jwt
from app.routes import register_blueprints


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    register_blueprints(app)

    from app import models  # noqa: F401 — register models before create_all

    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        from app.models.user_model import User
        identity = jwt_data["sub"]
        return User.query.get(int(identity))

    @app.errorhandler(OperationalError)
    @app.errorhandler(ProgrammingError)
    def handle_db_error(err):
        return jsonify({"error": "Database connection failed.", "details": str(err)}), 503

    @app.errorhandler(404)
    def not_found(err):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(500)
    def internal_error(err):
        return jsonify({"error": "Internal server error."}), 500

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app
