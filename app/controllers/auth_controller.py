from flask import jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, get_jwt

from app.extensions import db
from app.models.user_model import User


VALID_PROGRAMS = {"mechanical", "automobile", "vocational"}
VALID_ROLES = {"admin", "instructor", "student"}


def _validate_register_payload(data):
    errors = []
    if not data.get("email"):
        errors.append("email is required.")
    if not data.get("password"):
        errors.append("password is required.")
    if not data.get("full_name"):
