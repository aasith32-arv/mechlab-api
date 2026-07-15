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
