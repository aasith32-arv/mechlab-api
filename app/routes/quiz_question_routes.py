from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import quiz_controller as ctrl
from app.middleware import roles_required

quiz_questions_bp = Blueprint("quiz_questions", __name__, url_prefix="/api/quiz-questions")


@quiz_questions_bp.put("/<int:question_id>")
@jwt_required()
@roles_required("instructor")
def update_question(question_id):
    return ctrl.update_quiz_question(question_id)


@quiz_questions_bp.delete("/<int:question_id>")
@jwt_required()
@roles_required("instructor")
def delete_question(question_id):
    return ctrl.delete_quiz_question(question_id)
