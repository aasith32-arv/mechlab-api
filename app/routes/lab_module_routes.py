from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.controllers import lab_module_controller as ctrl
from app.middleware import roles_required

lab_modules_bp = Blueprint("lab_modules", __name__, url_prefix="/api/lab-modules")


@lab_modules_bp.get("")
@jwt_required()
def list_modules():
    return ctrl.get_lab_modules()


@lab_modules_bp.get("/export")
@jwt_required()
@roles_required("admin")
def export_modules():
    if request.args.get("format") == "pdf":
        return ctrl.export_lab_modules_pdf()
    return ctrl.export_lab_modules_csv()


@lab_modules_bp.post("/import")
@jwt_required()
@roles_required("admin")
def import_modules():
    return ctrl.import_lab_modules_csv()


@lab_modules_bp.post("")
@jwt_required()
@roles_required("instructor", "admin")
def create_module():
    return ctrl.create_lab_module()


@lab_modules_bp.get("/<int:module_id>")
@jwt_required()
def get_module(module_id):
    return ctrl.get_lab_module(module_id)


@lab_modules_bp.put("/<int:module_id>")
@jwt_required()
@roles_required("instructor", "admin")
def update_module(module_id):
    return ctrl.update_lab_module(module_id)


@lab_modules_bp.patch("/<int:module_id>/publish")
@jwt_required()
@roles_required("instructor", "admin")
def publish_module(module_id):
    return ctrl.publish_lab_module(module_id)


@lab_modules_bp.delete("/<int:module_id>")
@jwt_required()
@roles_required("instructor", "admin")
def delete_module(module_id):
    return ctrl.delete_lab_module(module_id)
