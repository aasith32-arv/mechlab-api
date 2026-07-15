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
