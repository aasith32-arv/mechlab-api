from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import quiz_controller as ctrl
from app.middleware import roles_required

quizzes_bp = Blueprint("quizzes", __name__, url_prefix="/api/quizzes")


@quizzes_bp.get("")
@jwt_required()
def list_quizzes():
    return ctrl.get_quizzes()


@quizzes_bp.post("")
@jwt_required()
@roles_required("instructor", "admin")
def create_quiz():
    return ctrl.create_quiz()


@quizzes_bp.get("/<int:quiz_id>")
@jwt_required()
def get_quiz(quiz_id):
    return ctrl.get_quiz(quiz_id)


@quizzes_bp.put("/<int:quiz_id>")
@jwt_required()
@roles_required("instructor", "admin")
def update_quiz(quiz_id):
    return ctrl.update_quiz(quiz_id)


@quizzes_bp.delete("/<int:quiz_id>")
@jwt_required()
@roles_required("instructor", "admin")
def delete_quiz(quiz_id):
    return ctrl.delete_quiz(quiz_id)


@quizzes_bp.post("/<int:quiz_id>/questions")
@jwt_required()
@roles_required("instructor")
def add_question(quiz_id):
    return ctrl.add_quiz_question(quiz_id)
