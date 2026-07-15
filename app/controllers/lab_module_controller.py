from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.extensions import db
from app.middleware import owner_or_roles
from app.models.lab_module_model import LabModule
from app.utils.csv_utils import rows_to_csv_response, parse_csv_file
from app.utils.pdf_utils import table_pdf_response

VALID_DIFFICULTIES = {"beginner", "intermediate", "advanced"}


def _validate_lab_module_payload(data, module_id=None):
    errors = []
    if not module_id:
        if not data.get("name"):
            errors.append("name is required.")
        if not data.get("slug"):
