from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import quiz_attempt_controller as ctrl
from app.middleware import roles_required

quiz_attempts_bp = Blueprint("quiz_attempts", __name__, url_prefix="/api/quiz-attempts")


@quiz_attempts_bp.post("")
@jwt_required()
@roles_required("student")
def start_attempt():
    return ctrl.start_quiz_attempt()


@quiz_attempts_bp.get("/my")
@jwt_required()
@roles_required("student")
def my_attempts():
    return ctrl.get_my_quiz_attempts()


@quiz_attempts_bp.get("/<int:attempt_id>")
@jwt_required()
def get_attempt(attempt_id):
    return ctrl.get_quiz_attempt(attempt_id)


@quiz_attempts_bp.put("/<int:attempt_id>")
@jwt_required()
@roles_required("student")
def update_attempt(attempt_id):
    return ctrl.update_quiz_attempt(attempt_id)


@quiz_attempts_bp.post("/<int:attempt_id>/submit")
@jwt_required()
@roles_required("student")
def submit_attempt(attempt_id):
    return ctrl.submit_quiz_attempt(attempt_id)
