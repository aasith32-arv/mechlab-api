from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity

from app.extensions import db
from app.middleware import owner_or_roles
from app.models.learning_resource_model import LearningResource
from app.models.lab_module_model import LabModule

VALID_TYPES = {"video", "pdf", "article", "manual"}


def _validate_resource_payload(data, resource_id=None):
    errors = []
    if not resource_id:
        if not data.get("lab_module_id"):
            errors.append("lab_module_id is required.")
        if not data.get("title"):
            errors.append("title is required.")
        if not data.get("resource_type"):
            errors.append("resource_type is required.")
        if not data.get("url"):
            errors.append("url is required.")
    if "resource_type" in data and data["resource_type"] not in VALID_TYPES:
        errors.append("Invalid resource_type.")
    if "lab_module_id" in data and not LabModule.query.get(data["lab_module_id"]):
        errors.append("lab_module_id not found.")
    return errors


def create_learning_resource():
    data = request.get_json(silent=True) or {}
    errors = _validate_resource_payload(data)
    if errors:
        return jsonify({"errors": errors}), 400

    instructor_id = int(get_jwt_identity())
