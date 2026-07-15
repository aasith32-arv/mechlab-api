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
    try:
        resource = LearningResource(
            lab_module_id=data["lab_module_id"],
            instructor_id=instructor_id,
            title=data["title"].strip(),
            resource_type=data["resource_type"],
            url=data["url"].strip(),
            description=data.get("description"),
        )
        db.session.add(resource)
        db.session.commit()
        return jsonify({"message": "Resource created.", "learning_resource": resource.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def get_learning_resources():
    module_id = request.args.get("module_id")
    resource_type = request.args.get("type")

    query = LearningResource.query
    if module_id:
        query = query.filter_by(lab_module_id=int(module_id))
    if resource_type:
        query = query.filter_by(resource_type=resource_type)

    resources = query.order_by(LearningResource.created_at.desc()).all()
    return jsonify({"learning_resources": [r.to_dict() for r in resources]}), 200


def get_learning_resource(resource_id):
    resource = LearningResource.query.get(resource_id)
    if not resource:
        return jsonify({"error": "Learning resource not found."}), 404
    return jsonify({"learning_resource": resource.to_dict()}), 200


def update_learning_resource(resource_id):
    resource = LearningResource.query.get(resource_id)
    if not resource:
        return jsonify({"error": "Learning resource not found."}), 404
    if not owner_or_roles(resource.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    errors = _validate_resource_payload(data, resource_id)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        for field in ("lab_module_id", "title", "resource_type", "url", "description"):
            if field in data and data[field] is not None:
                setattr(resource, field, data[field])
        db.session.commit()
        return jsonify({"message": "Resource updated.", "learning_resource": resource.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def delete_learning_resource(resource_id):
    resource = LearningResource.query.get(resource_id)
    if not resource:
        return jsonify({"error": "Learning resource not found."}), 404
    if not owner_or_roles(resource.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    try:
        db.session.delete(resource)
        db.session.commit()
        return jsonify({"message": "Resource deleted."}), 200
    except Exception:
        db.session.rollback()
        raise
