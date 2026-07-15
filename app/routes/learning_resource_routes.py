from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import learning_resource_controller as ctrl
from app.middleware import roles_required

resources_bp = Blueprint("resources", __name__, url_prefix="/api/resources")


@resources_bp.get("")
@jwt_required()
def list_resources():
    return ctrl.get_learning_resources()


@resources_bp.post("")
@jwt_required()
@roles_required("instructor", "admin")
def create_resource():
    return ctrl.create_learning_resource()


@resources_bp.get("/<int:resource_id>")
@jwt_required()
def get_resource(resource_id):
    return ctrl.get_learning_resource(resource_id)


@resources_bp.put("/<int:resource_id>")
@jwt_required()
@roles_required("instructor", "admin")
def update_resource(resource_id):
    return ctrl.update_learning_resource(resource_id)


@resources_bp.delete("/<int:resource_id>")
@jwt_required()
@roles_required("instructor", "admin")
def delete_resource(resource_id):
    return ctrl.delete_learning_resource(resource_id)
