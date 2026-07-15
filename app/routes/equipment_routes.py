from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.controllers import equipment_controller as ctrl
from app.middleware import roles_required

equipment_bp = Blueprint("equipment", __name__, url_prefix="/api/equipment")


@equipment_bp.get("")
@jwt_required()
def list_equipment():
    return ctrl.get_equipment_list()


@equipment_bp.get("/export")
@jwt_required()
@roles_required("admin")
def export_equipment():
    if request.args.get("format") == "pdf":
        return ctrl.export_equipment_pdf()
    return ctrl.export_equipment_csv()


@equipment_bp.post("/import")
@jwt_required()
@roles_required("admin")
def import_equipment():
    return ctrl.import_equipment_csv()


@equipment_bp.post("")
@jwt_required()
@roles_required("instructor", "admin")
def create_equipment():
    return ctrl.create_equipment()


@equipment_bp.get("/<int:equipment_id>")
@jwt_required()
def get_equipment(equipment_id):
    return ctrl.get_equipment(equipment_id)


@equipment_bp.put("/<int:equipment_id>")
@jwt_required()
@roles_required("instructor", "admin")
def update_equipment(equipment_id):
    return ctrl.update_equipment(equipment_id)


@equipment_bp.delete("/<int:equipment_id>")
@jwt_required()
@roles_required("admin")
def delete_equipment(equipment_id):
    return ctrl.delete_equipment(equipment_id)
