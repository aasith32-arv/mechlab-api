from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, get_jwt
from datetime import datetime

from app.extensions import db
from app.middleware import owner_or_roles
from app.models.assignment_model import Assignment
from app.models.experiment_model import Experiment
from app.models.user_model import User


def create_assignment():
    data = request.get_json(silent=True) or {}
    errors = []
    if not data.get("student_id"):
        errors.append("student_id is required.")
    if not data.get("experiment_id"):
        errors.append("experiment_id is required.")
    if errors:
        return jsonify({"errors": errors}), 400

    if not User.query.get(data["student_id"]):
        return jsonify({"error": "Student not found."}), 404
    if not Experiment.query.get(data["experiment_id"]):
        return jsonify({"error": "Experiment not found."}), 404

    if Assignment.query.filter_by(student_id=data["student_id"], experiment_id=data["experiment_id"]).first():
        return jsonify({"error": "Assignment already exists for this student and experiment."}), 400

    instructor_id = int(get_jwt_identity())
    due_at = None
    if data.get("due_at"):
        try:
            due_at = datetime.fromisoformat(data["due_at"].replace("Z", "+00:00")).replace(tzinfo=None)
        except ValueError:
            return jsonify({"errors": ["Invalid due_at format."]}), 400

    try:
        assignment = Assignment(
            instructor_id=instructor_id,
            student_id=data["student_id"],
            experiment_id=data["experiment_id"],
            due_at=due_at,
            notes=data.get("notes"),
            status="assigned",
        )
        db.session.add(assignment)
        db.session.commit()
        return jsonify({"message": "Assignment created.", "assignment": assignment.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def get_my_assignments():
    student_id = int(get_jwt_identity())
    status = request.args.get("status")

    query = Assignment.query.filter_by(student_id=student_id)
    if status:
        query = query.filter_by(status=status)

    assignments = query.order_by(Assignment.created_at.desc()).all()
    return jsonify({"assignments": [a.to_dict() for a in assignments]}), 200


def get_assignments():
    claims = get_jwt()
    role = claims.get("role")
    user_id = int(get_jwt_identity())

    if role == "instructor":
        query = Assignment.query.filter_by(instructor_id=user_id)
    else:
        query = Assignment.query

    assignments = query.order_by(Assignment.created_at.desc()).all()
    return jsonify({"assignments": [a.to_dict() for a in assignments]}), 200


def get_assignment(assignment_id):
    assignment = Assignment.query.get(assignment_id)
    if not assignment:
        return jsonify({"error": "Assignment not found."}), 404

    claims = get_jwt()
    role = claims.get("role")
    user_id = int(get_jwt_identity())
    if role == "student" and assignment.student_id != user_id:
        return jsonify({"error": "Forbidden."}), 403
    if role == "instructor" and assignment.instructor_id != user_id:
        return jsonify({"error": "Forbidden."}), 403

    return jsonify({"assignment": assignment.to_dict()}), 200


def update_assignment(assignment_id):
    assignment = Assignment.query.get(assignment_id)
    if not assignment:
        return jsonify({"error": "Assignment not found."}), 404
    if not owner_or_roles(assignment.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    try:
        if "due_at" in data:
            if data["due_at"]:
                assignment.due_at = datetime.fromisoformat(data["due_at"].replace("Z", "+00:00")).replace(tzinfo=None)
            else:
                assignment.due_at = None
        if "notes" in data:
            assignment.notes = data["notes"]
        if "status" in data:
            assignment.status = data["status"]
        db.session.commit()
        return jsonify({"message": "Assignment updated.", "assignment": assignment.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def delete_assignment(assignment_id):
    assignment = Assignment.query.get(assignment_id)
    if not assignment:
        return jsonify({"error": "Assignment not found."}), 404
    if not owner_or_roles(assignment.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    try:
        db.session.delete(assignment)
        db.session.commit()
        return jsonify({"message": "Assignment deleted."}), 200
    except Exception:
        db.session.rollback()
        raise
