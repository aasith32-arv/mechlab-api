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
