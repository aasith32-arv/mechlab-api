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

    student_id = int(get_jwt_identity())
    quiz = Quiz.query.get(data["quiz_id"])
    if not quiz or not quiz.is_published:
        return jsonify({"error": "Quiz not found."}), 404

    existing = QuizAttempt.query.filter_by(student_id=student_id, quiz_id=quiz.id).first()
    if existing:
        return jsonify({"quiz_attempt": existing.to_dict()}), 200

    try:
        attempt = QuizAttempt(student_id=student_id, quiz_id=quiz.id, status="in_progress", answers="{}")
        db.session.add(attempt)
        db.session.commit()
        return jsonify({"message": "Attempt started.", "quiz_attempt": attempt.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise

