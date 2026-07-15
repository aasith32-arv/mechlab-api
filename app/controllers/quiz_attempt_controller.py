import json

from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.extensions import db
from app.models.quiz_attempt_model import QuizAttempt
from app.models.quiz_model import Quiz
from app.models.quiz_question_model import QuizQuestion
from app.models.progress_record_model import ProgressRecord
from app.utils import utc_now


def start_quiz_attempt():
    data = request.get_json(silent=True) or {}
    if not data.get("quiz_id"):
        return jsonify({"errors": ["quiz_id is required."]}), 400

