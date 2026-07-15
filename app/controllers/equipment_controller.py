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
