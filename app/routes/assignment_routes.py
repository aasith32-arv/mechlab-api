from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import assignment_controller as ctrl
from app.middleware import roles_required

assignments_bp = Blueprint("assignments", __name__, url_prefix="/api/assignments")


@assignments_bp.post("")
@jwt_required()
@roles_required("instructor")
def create_assignment():
    return ctrl.create_assignment()


@assignments_bp.get("/my")
@jwt_required()
@roles_required("student")
def my_assignments():
    return ctrl.get_my_assignments()


@assignments_bp.get("")
@jwt_required()
@roles_required("instructor", "admin")
def list_assignments():
    return ctrl.get_assignments()


@assignments_bp.get("/<int:assignment_id>")
@jwt_required()
def get_assignment(assignment_id):
    return ctrl.get_assignment(assignment_id)


@assignments_bp.patch("/<int:assignment_id>")
@jwt_required()
@roles_required("instructor")
def update_assignment(assignment_id):
    return ctrl.update_assignment(assignment_id)


@assignments_bp.delete("/<int:assignment_id>")
@jwt_required()
@roles_required("instructor", "admin")
def delete_assignment(assignment_id):
    return ctrl.delete_assignment(assignment_id)
