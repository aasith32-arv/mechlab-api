from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import assistant_controller as ctrl
from app.middleware import roles_required

assistant_bp = Blueprint("assistant", __name__, url_prefix="/api/assistant")
tools_bp = Blueprint("tools", __name__, url_prefix="/api/tools")


@assistant_bp.post("/chat")
@jwt_required()
@roles_required("student", "instructor")
def chat():
    return ctrl.chat()


@tools_bp.post("/equipment-guide")
@jwt_required()
@roles_required("instructor", "admin")
def equipment_guide():
    return ctrl.equipment_guide()


@tools_bp.post("/quiz-suggest")
@jwt_required()
@roles_required("instructor", "admin")
def quiz_suggest():
    return ctrl.quiz_suggest()
