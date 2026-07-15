from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import experiment_controller as ctrl
from app.middleware import roles_required

experiments_bp = Blueprint("experiments", __name__, url_prefix="/api/experiments")


@experiments_bp.get("")
@jwt_required()
def list_experiments():
    return ctrl.get_experiments()


@experiments_bp.get("/export")
@jwt_required()
@roles_required("instructor", "admin")
def export_experiments():
    return ctrl.export_experiments_csv()


@experiments_bp.post("")
@jwt_required()
@roles_required("instructor", "admin")
def create_experiment():
    return ctrl.create_experiment()


@experiments_bp.get("/<int:experiment_id>")
@jwt_required()
def get_experiment(experiment_id):
    return ctrl.get_experiment(experiment_id)


@experiments_bp.put("/<int:experiment_id>")
@jwt_required()
@roles_required("instructor", "admin")
def update_experiment(experiment_id):
    return ctrl.update_experiment(experiment_id)


@experiments_bp.patch("/<int:experiment_id>/publish")
@jwt_required()
@roles_required("instructor", "admin")
def publish_experiment(experiment_id):
    return ctrl.publish_experiment(experiment_id)


@experiments_bp.delete("/<int:experiment_id>")
@jwt_required()
@roles_required("instructor", "admin")
def delete_experiment(experiment_id):
    return ctrl.delete_experiment(experiment_id)


@experiments_bp.post("/<int:experiment_id>/equipment")
@jwt_required()
@roles_required("instructor")
def add_equipment(experiment_id):
    return ctrl.add_experiment_equipment(experiment_id)


@experiments_bp.delete("/<int:experiment_id>/equipment/<int:link_id>")
@jwt_required()
@roles_required("instructor")
def remove_equipment(experiment_id, link_id):
    return ctrl.remove_experiment_equipment(experiment_id, link_id)


@experiments_bp.get("/<int:experiment_id>/pdf")
@jwt_required()
@roles_required("instructor", "admin")
def export_pdf(experiment_id):
    return ctrl.export_experiment_pdf(experiment_id)
