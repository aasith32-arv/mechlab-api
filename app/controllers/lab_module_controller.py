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
            errors.append("slug is required.")
        if not data.get("difficulty"):
            errors.append("difficulty is required.")
    if "slug" in data:
        existing = LabModule.query.filter_by(slug=data["slug"].strip()).first()
        if existing and existing.id != module_id:
            errors.append("slug already exists.")
    if "difficulty" in data and data["difficulty"] not in VALID_DIFFICULTIES:
        errors.append("Invalid difficulty.")
    return errors


def create_lab_module():
    data = request.get_json(silent=True) or {}
    errors = _validate_lab_module_payload(data)
    if errors:
        return jsonify({"errors": errors}), 400

