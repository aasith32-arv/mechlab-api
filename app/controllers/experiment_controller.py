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
    errors = _validate_experiment_payload(data)
    if errors:
        return jsonify({"errors": errors}), 400

    instructor_id = int(get_jwt_identity())
    try:
        experiment = Experiment(
            lab_module_id=data["lab_module_id"],
            instructor_id=instructor_id,
            title=data["title"].strip(),
            description=data.get("description"),
            duration_mins=int(data["duration_mins"]),
            max_score=int(data.get("max_score", 100)),
            simulation_type=data["simulation_type"],
            is_published=bool(data.get("is_published", False)),
        )
        db.session.add(experiment)
        db.session.commit()
        return jsonify({"message": "Experiment created.", "experiment": experiment.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def get_experiments():
    module_id = request.args.get("module_id")
    published = request.args.get("published")

    claims = get_jwt()
    role = claims.get("role")
    query = Experiment.query
    if role == "student":
        query = query.filter_by(is_published=True)
    if module_id:
        query = query.filter_by(lab_module_id=int(module_id))
    if published == "true":
        query = query.filter_by(is_published=True)
    elif published == "false":
        query = query.filter_by(is_published=False)

    experiments = query.order_by(Experiment.created_at.desc()).all()
    return jsonify({"experiments": [e.to_dict() for e in experiments]}), 200


def get_experiment(experiment_id):
    experiment = Experiment.query.get(experiment_id)
    if not experiment:
        return jsonify({"error": "Experiment not found."}), 404

    claims = get_jwt()
    role = claims.get("role")
    user_id = int(get_jwt_identity())
    if role == "student" and not experiment.is_published:
        return jsonify({"error": "Experiment not found."}), 404
    if role == "instructor" and not experiment.is_published and experiment.instructor_id != user_id:
        return jsonify({"error": "Experiment not found."}), 404

    return jsonify({"experiment": experiment.to_dict(include_equipment=True)}), 200


def update_experiment(experiment_id):
    experiment = Experiment.query.get(experiment_id)
    if not experiment:
        return jsonify({"error": "Experiment not found."}), 404
    if not owner_or_roles(experiment.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    errors = _validate_experiment_payload(data, experiment_id)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        for field in ("lab_module_id", "title", "description", "duration_mins", "max_score", "simulation_type"):
            if field in data and data[field] is not None:
                setattr(experiment, field, int(data[field]) if field in ("duration_mins", "max_score", "lab_module_id") else data[field])
        if "is_published" in data:
            experiment.is_published = bool(data["is_published"])
        db.session.commit()
        return jsonify({"message": "Experiment updated.", "experiment": experiment.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def publish_experiment(experiment_id):
    experiment = Experiment.query.get(experiment_id)
    if not experiment:
        return jsonify({"error": "Experiment not found."}), 404
    if not owner_or_roles(experiment.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    try:
        experiment.is_published = bool(data.get("is_published", True))
        db.session.commit()
        return jsonify({"message": "Publish status updated.", "experiment": experiment.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def delete_experiment(experiment_id):
    experiment = Experiment.query.get(experiment_id)
    if not experiment:
        return jsonify({"error": "Experiment not found."}), 404
    if not owner_or_roles(experiment.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    try:
        db.session.delete(experiment)
        db.session.commit()
        return jsonify({"message": "Experiment deleted."}), 200
    except Exception:
        db.session.rollback()
        raise


def add_experiment_equipment(experiment_id):
    experiment = Experiment.query.get(experiment_id)
    if not experiment:
        return jsonify({"error": "Experiment not found."}), 404
    if not owner_or_roles(experiment.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    errors = []
    if not data.get("equipment_id"):
        errors.append("equipment_id is required.")
    if not data.get("role"):
        errors.append("role is required.")
    elif data.get("role") not in VALID_ROLES:
        errors.append("Invalid role.")
    if errors:
        return jsonify({"errors": errors}), 400

    if not Equipment.query.get(data["equipment_id"]):
        return jsonify({"error": "Equipment not found."}), 404
    if ExperimentEquipment.query.filter_by(experiment_id=experiment_id, equipment_id=data["equipment_id"]).first():
        return jsonify({"error": "Equipment already linked to this experiment."}), 400

    try:
        link = ExperimentEquipment(
            experiment_id=experiment_id,
            equipment_id=data["equipment_id"],
            role=data["role"],
            step_order=int(data.get("step_order", 1)),
            instructions=data.get("instructions"),
        )
        db.session.add(link)
        db.session.commit()
        return jsonify({"message": "Equipment linked.", "equipment_link": link.to_dict(include_equipment=True)}), 201
    except Exception:
        db.session.rollback()
        raise


def remove_experiment_equipment(experiment_id, link_id):
    experiment = Experiment.query.get(experiment_id)
    if not experiment:
        return jsonify({"error": "Experiment not found."}), 404
    if not owner_or_roles(experiment.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    link = ExperimentEquipment.query.filter_by(id=link_id, experiment_id=experiment_id).first()
    if not link:
        return jsonify({"error": "Equipment link not found."}), 404

    try:
        db.session.delete(link)
        db.session.commit()
        return jsonify({"message": "Equipment link removed."}), 200
    except Exception:
        db.session.rollback()
        raise


def export_experiment_pdf(experiment_id):
    experiment = Experiment.query.get(experiment_id)
    if not experiment:
        return jsonify({"error": "Experiment not found."}), 404
    if not owner_or_roles(experiment.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    sections = [
        {"heading": "Objectives", "lines": [experiment.description or "N/A"]},
        {"heading": "Details", "lines": [
            f"Duration: {experiment.duration_mins} minutes",
            f"Max score: {experiment.max_score}",
            f"Type: {experiment.simulation_type}",
        ]},
    ]
    equip_lines = []
    for link in experiment.equipment_links.order_by(ExperimentEquipment.step_order):
        name = link.equipment.name if link.equipment else str(link.equipment_id)
        equip_lines.append(f"{link.step_order}. {name} ({link.role}): {link.instructions or ''}")
    sections.append({"heading": "Equipment", "lines": equip_lines or ["None linked."]})

    return document_pdf_response(f"experiment_{experiment_id}.pdf", experiment.title, sections)


def export_experiments_csv():
    headers = ["module", "title", "simulation_type", "duration_mins", "max_score", "equipment_count", "is_published", "created_at"]
    rows = []
    for exp in Experiment.query.order_by(Experiment.id).all():
        module_name = exp.lab_module.name if exp.lab_module else ""
        rows.append([
            module_name,
            exp.title,
            exp.simulation_type,
            exp.duration_mins,
            exp.max_score,
            exp.equipment_links.count(),
            exp.is_published,
            exp.created_at.isoformat() if exp.created_at else "",
        ])
    return rows_to_csv_response("experiments.csv", headers, rows)
