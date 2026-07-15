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
    module_id = data.get("module_id")

    context = {}
    if module_id:
        module = LabModule.query.get(module_id)
        if module:
            context["module_name"] = module.name
    if session_id:
        session = ExperimentSession.query.get(session_id)
        if session:
            experiment = Experiment.query.get(session.experiment_id)
            context["experiment_title"] = experiment.title if experiment else None
            context["recent_steps"] = [
                s.action_description for s in session.steps.order_by(None).limit(5)
            ]

    reply = ai_service.chat_assistant(data["message"], context)

    try:
        db.session.add(AIConversation(user_id=user_id, experiment_session_id=session_id, role="user", message=data["message"]))
        db.session.add(AIConversation(user_id=user_id, experiment_session_id=session_id, role="assistant", message=reply))
        db.session.commit()
    except Exception:
        db.session.rollback()

    return jsonify({"message": "Chat response.", "reply": reply}), 200


def equipment_guide():
    data = request.get_json(silent=True) or {}
    if not data.get("equipment_name"):
        return jsonify({"errors": ["equipment_name is required."]}), 400

    guide = ai_service.generate_equipment_guide(
        data["equipment_name"],
        data.get("category", "manufacturing"),
    )
    return jsonify({"message": "Equipment guide generated.", "guide": guide}), 200


def quiz_suggest():
    data = request.get_json(silent=True) or {}
    if not data.get("topic"):
        return jsonify({"errors": ["topic is required."]}), 400

    module_name = "General"
    if data.get("module_id"):
        module = LabModule.query.get(data["module_id"])
        if module:
            module_name = module.name

    questions = ai_service.suggest_quiz_questions(
        data["topic"],
        module_name,
        data.get("count", 5),
    )
    return jsonify({"message": "Questions suggested.", "questions": questions}), 200
