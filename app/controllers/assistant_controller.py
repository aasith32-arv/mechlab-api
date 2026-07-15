from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity

from app.extensions import db
from app.models.ai_conversation_model import AIConversation
from app.models.experiment_session_model import ExperimentSession
from app.models.lab_module_model import LabModule
from app.models.experiment_model import Experiment
from app.services import ai_service


def chat():
    data = request.get_json(silent=True) or {}
    if not data.get("message"):
        return jsonify({"errors": ["message is required."]}), 400

    user_id = int(get_jwt_identity())
    session_id = data.get("session_id")
