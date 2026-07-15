from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.extensions import db
from app.middleware import owner_or_roles
from app.models.experiment_model import Experiment
from app.models.experiment_equipment_model import ExperimentEquipment
from app.models.equipment_model import Equipment
from app.models.lab_module_model import LabModule
from app.utils.csv_utils import rows_to_csv_response
from app.utils.pdf_utils import document_pdf_response

VALID_SIM_TYPES = {"procedure", "troubleshooting", "assembly", "measurement"}
VALID_ROLES = {"primary", "secondary", "tool"}


def _validate_experiment_payload(data, experiment_id=None):
    errors = []
    if not experiment_id:
        if not data.get("lab_module_id"):
            errors.append("lab_module_id is required.")
        if not data.get("title"):
            errors.append("title is required.")
        if not data.get("duration_mins"):
            errors.append("duration_mins is required.")
        if not data.get("simulation_type"):
            errors.append("simulation_type is required.")
    if "simulation_type" in data and data["simulation_type"] not in VALID_SIM_TYPES:
        errors.append("Invalid simulation_type.")
    if "lab_module_id" in data and not LabModule.query.get(data["lab_module_id"]):
        errors.append("lab_module_id not found.")
    return errors


def create_experiment():
    data = request.get_json(silent=True) or {}
