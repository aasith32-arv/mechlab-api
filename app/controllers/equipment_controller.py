from flask import jsonify, request

from app.extensions import db
from app.models.equipment_model import Equipment
from app.utils.csv_utils import rows_to_csv_response, parse_csv_file
from app.utils.pdf_utils import table_pdf_response

VALID_CATEGORIES = {"manufacturing", "automotive", "thermal", "fluid", "material"}


def _validate_equipment_payload(data, equipment_id=None):
    errors = []
    if not equipment_id:
        if not data.get("name"):
            errors.append("name is required.")
        if not data.get("slug"):
            errors.append("slug is required.")
        if not data.get("category"):
            errors.append("category is required.")
    if "name" in data:
        existing = Equipment.query.filter_by(name=data["name"].strip()).first()
        if existing and existing.id != equipment_id:
            errors.append("name already exists.")
    if "slug" in data:
        existing = Equipment.query.filter_by(slug=data["slug"].strip()).first()
        if existing and existing.id != equipment_id:
            errors.append("slug already exists.")
    if "category" in data and data["category"] not in VALID_CATEGORIES:
        errors.append("Invalid category.")
    return errors


def create_equipment():
    data = request.get_json(silent=True) or {}
    errors = _validate_equipment_payload(data)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        item = Equipment(
            name=data["name"].strip(),
            slug=data["slug"].strip(),
            category=data["category"],
            description=data.get("description"),
            model_3d_url=data.get("model_3d_url"),
            operation_steps=data.get("operation_steps"),
            safety_notes=data.get("safety_notes"),
            is_active=bool(data.get("is_active", True)),
        )
        db.session.add(item)
        db.session.commit()
        return jsonify({"message": "Equipment created.", "equipment": item.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def get_equipment_list():
    q = request.args.get("q", "").strip()
    category = request.args.get("category")
    active = request.args.get("active")

    query = Equipment.query
    if q:
        query = query.filter(Equipment.name.ilike(f"%{q}%"))
    if category:
        query = query.filter_by(category=category)
    if active == "true":
        query = query.filter_by(is_active=True)
    elif active == "false":
        query = query.filter_by(is_active=False)

    items = query.order_by(Equipment.name).all()
    return jsonify({"equipment": [e.to_dict() for e in items]}), 200


def get_equipment(equipment_id):
    item = Equipment.query.get(equipment_id)
    if not item:
        return jsonify({"error": "Equipment not found."}), 404
    return jsonify({"equipment": item.to_dict()}), 200


def update_equipment(equipment_id):
    item = Equipment.query.get(equipment_id)
    if not item:
        return jsonify({"error": "Equipment not found."}), 404

    data = request.get_json(silent=True) or {}
    errors = _validate_equipment_payload(data, equipment_id)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        for field in ("name", "slug", "category", "description", "model_3d_url", "operation_steps", "safety_notes"):
            if field in data:
                val = data[field]
                setattr(item, field, val.strip() if field in ("name", "slug") and val else val)
        if "is_active" in data:
            item.is_active = bool(data["is_active"])
        db.session.commit()
        return jsonify({"message": "Equipment updated.", "equipment": item.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def delete_equipment(equipment_id):
    item = Equipment.query.get(equipment_id)
    if not item:
        return jsonify({"error": "Equipment not found."}), 404

    try:
        db.session.delete(item)
        db.session.commit()
        return jsonify({"message": "Equipment deleted."}), 200
    except Exception:
        db.session.rollback()
        raise


def export_equipment_csv():
    headers = ["name", "slug", "category", "description", "safety_notes"]
    rows = [
        [e.name, e.slug, e.category, e.description or "", e.safety_notes or ""]
        for e in Equipment.query.order_by(Equipment.id).all()
    ]
    return rows_to_csv_response("equipment.csv", headers, rows)


def export_equipment_pdf():
    headers = ["Name", "Category", "Active", "Description"]
    rows = [[e.name, e.category, e.is_active, (e.description or "")[:80]] for e in Equipment.query.all()]
    return table_pdf_response("equipment.pdf", "Equipment Catalog", headers, rows)


def import_equipment_csv():
    rows, errors = parse_csv_file(request.files.get("file"), ["name", "slug", "category", "description", "safety_notes"])
    if errors:
        return jsonify({"errors": errors}), 400

    created = skipped = 0
    row_errors = []
    for i, row in enumerate(rows, start=2):
        if Equipment.query.filter((Equipment.name == row["name"]) | (Equipment.slug == row["slug"])).first():
            skipped += 1
            continue
        if row["category"] not in VALID_CATEGORIES:
            row_errors.append({"row": i, "message": "Invalid category."})
            continue
        try:
            item = Equipment(
                name=row["name"],
                slug=row["slug"],
                category=row["category"],
                description=row.get("description"),
                safety_notes=row.get("safety_notes"),
            )
            db.session.add(item)
            created += 1
        except Exception as exc:
            row_errors.append({"row": i, "message": str(exc)})

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({"created": created, "skipped": skipped, "errors": row_errors}), 200
