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
