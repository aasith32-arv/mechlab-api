from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import user_controller as ctrl
from app.middleware import roles_required

users_bp = Blueprint("users", __name__, url_prefix="/api/users")


@users_bp.get("")
@jwt_required()
@roles_required("admin")
def list_users():
    return ctrl.get_users()


@users_bp.get("/export")
@jwt_required()
@roles_required("admin")
def export_users():
    return ctrl.export_users_csv()


@users_bp.post("/import")
@jwt_required()
@roles_required("admin")
def import_users():
    return ctrl.import_users_csv()


@users_bp.get("/<int:user_id>")
@jwt_required()
def get_user(user_id):
    return ctrl.get_user(user_id)


@users_bp.put("/<int:user_id>")
@jwt_required()
def update_user(user_id):
    return ctrl.update_user(user_id)


@users_bp.patch("/<int:user_id>/status")
@jwt_required()
@roles_required("admin")
def patch_status(user_id):
    return ctrl.patch_user_status(user_id)


@users_bp.delete("/<int:user_id>")
@jwt_required()
@roles_required("admin")
def delete_user(user_id):
    return ctrl.delete_user(user_id)
