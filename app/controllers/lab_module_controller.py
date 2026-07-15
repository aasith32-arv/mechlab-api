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

    instructor_id = int(get_jwt_identity())
    try:
        module = LabModule(
            instructor_id=instructor_id,
            name=data["name"].strip(),
            slug=data["slug"].strip(),
            description=data.get("description"),
            difficulty=data["difficulty"],
            thumbnail_url=data.get("thumbnail_url"),
            is_published=bool(data.get("is_published", False)),
        )
        db.session.add(module)
        db.session.commit()
        return jsonify({"message": "Lab module created.", "lab_module": module.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def get_lab_modules():
    q = request.args.get("q", "").strip()
    difficulty = request.args.get("difficulty")
    published = request.args.get("published")

    claims = get_jwt()
    role = claims.get("role")
    query = LabModule.query
    if role == "student":
        query = query.filter_by(is_published=True)
    if q:
        query = query.filter(LabModule.name.ilike(f"%{q}%"))
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    if published == "true":
        query = query.filter_by(is_published=True)
    elif published == "false":
        query = query.filter_by(is_published=False)

    modules = query.order_by(LabModule.created_at.desc()).all()
    return jsonify({"lab_modules": [m.to_dict() for m in modules]}), 200


def get_lab_module(module_id):
    module = LabModule.query.get(module_id)
    if not module:
        return jsonify({"error": "Lab module not found."}), 404

    claims = get_jwt()
    role = claims.get("role")
    user_id = int(get_jwt_identity())
    if role == "student" and not module.is_published:
        return jsonify({"error": "Lab module not found."}), 404
    if role == "instructor" and not module.is_published and module.instructor_id != user_id:
        return jsonify({"error": "Lab module not found."}), 404

    return jsonify({"lab_module": module.to_dict()}), 200


def update_lab_module(module_id):
    module = LabModule.query.get(module_id)
    if not module:
        return jsonify({"error": "Lab module not found."}), 404

    if not owner_or_roles(module.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    errors = _validate_lab_module_payload(data, module_id)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        for field in ("name", "slug", "description", "difficulty", "thumbnail_url"):
            if field in data and data[field] is not None:
                setattr(module, field, data[field].strip() if field in ("name", "slug") else data[field])
        if "is_published" in data:
            module.is_published = bool(data["is_published"])
        db.session.commit()
        return jsonify({"message": "Lab module updated.", "lab_module": module.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def publish_lab_module(module_id):
    module = LabModule.query.get(module_id)
    if not module:
        return jsonify({"error": "Lab module not found."}), 404
    if not owner_or_roles(module.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    try:
        module.is_published = bool(data.get("is_published", True))
        db.session.commit()
        return jsonify({"message": "Publish status updated.", "lab_module": module.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def delete_lab_module(module_id):
    module = LabModule.query.get(module_id)
    if not module:
        return jsonify({"error": "Lab module not found."}), 404
    if not owner_or_roles(module.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    try:
        db.session.delete(module)
        db.session.commit()
        return jsonify({"message": "Lab module deleted."}), 200
    except Exception:
        db.session.rollback()
        raise


def export_lab_modules_csv():
    headers = ["name", "slug", "description", "difficulty", "is_published", "created_at"]
    rows = [
        [m.name, m.slug, m.description or "", m.difficulty, m.is_published, m.created_at.isoformat() if m.created_at else ""]
        for m in LabModule.query.order_by(LabModule.id).all()
    ]
    return rows_to_csv_response("lab_modules.csv", headers, rows)


def export_lab_modules_pdf():
    headers = ["Name", "Slug", "Difficulty", "Published"]
    rows = [[m.name, m.slug, m.difficulty, m.is_published] for m in LabModule.query.all()]
    return table_pdf_response("lab_modules.pdf", "Lab Modules Catalog", headers, rows)


def import_lab_modules_csv():
    rows, errors = parse_csv_file(request.files.get("file"), ["name", "slug", "description", "difficulty"])
    if errors:
        return jsonify({"errors": errors}), 400

    instructor_id = int(get_jwt_identity())
    created = skipped = 0
    row_errors = []
    for i, row in enumerate(rows, start=2):
        if LabModule.query.filter_by(slug=row["slug"]).first():
            skipped += 1
            continue
        if row["difficulty"] not in VALID_DIFFICULTIES:
            row_errors.append({"row": i, "message": "Invalid difficulty."})
            continue
        try:
            module = LabModule(
                instructor_id=instructor_id,
                name=row["name"],
                slug=row["slug"],
                description=row.get("description"),
                difficulty=row["difficulty"],
                is_published=False,
            )
            db.session.add(module)
            created += 1
        except Exception as exc:
            row_errors.append({"row": i, "message": str(exc)})

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({"created": created, "skipped": skipped, "errors": row_errors}), 200
