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


def update_quiz_attempt(attempt_id):
    attempt = QuizAttempt.query.get(attempt_id)
    if not attempt:
        return jsonify({"error": "Quiz attempt not found."}), 404

    user_id = int(get_jwt_identity())
    if attempt.student_id != user_id:
        return jsonify({"error": "Forbidden."}), 403
    if attempt.status != "in_progress":
        return jsonify({"error": "Attempt is not in progress."}), 400

    data = request.get_json(silent=True) or {}
    if "answers" not in data:
        return jsonify({"errors": ["answers is required."]}), 400

    try:
        answers = data["answers"]
        attempt.answers = json.dumps(answers) if isinstance(answers, dict) else answers
        db.session.commit()
        return jsonify({"message": "Answers saved.", "quiz_attempt": attempt.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def submit_quiz_attempt(attempt_id):
    attempt = QuizAttempt.query.get(attempt_id)
    if not attempt:
        return jsonify({"error": "Quiz attempt not found."}), 404

    user_id = int(get_jwt_identity())
    if attempt.student_id != user_id:
        return jsonify({"error": "Forbidden."}), 403
    if attempt.status != "in_progress":
        return jsonify({"error": "Attempt already submitted."}), 400

    quiz = attempt.quiz
    answers = json.loads(attempt.answers or "{}")
    total_points = 0
    earned = 0
    for question in quiz.questions:
        total_points += question.points
        student_answer = answers.get(str(question.id), answers.get(question.id))
        if student_answer and str(student_answer).strip().lower() == str(question.correct_answer).strip().lower():
            earned += question.points

    percentage = (earned / total_points * 100) if total_points else 0
    passed = percentage >= quiz.pass_score

    try:
        attempt.score = earned
        attempt.percentage = round(percentage, 2)
        attempt.passed = passed
        attempt.status = "graded"
        attempt.submitted_at = utc_now()

        if passed:
            record = ProgressRecord.query.filter_by(
                student_id=attempt.student_id, lab_module_id=quiz.lab_module_id
            ).first()
            if record:
                record.quizzes_passed += 1
                record.last_activity_at = utc_now()

        db.session.commit()
        return jsonify({"message": "Attempt submitted.", "quiz_attempt": attempt.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def get_my_quiz_attempts():
    student_id = int(get_jwt_identity())
    attempts = QuizAttempt.query.filter_by(student_id=student_id).order_by(QuizAttempt.created_at.desc()).all()
    return jsonify({"quiz_attempts": [a.to_dict() for a in attempts]}), 200


def get_quiz_attempt(attempt_id):
    attempt = QuizAttempt.query.get(attempt_id)
    if not attempt:
        return jsonify({"error": "Quiz attempt not found."}), 404

    claims = get_jwt()
    user_id = int(get_jwt_identity())
    if claims.get("role") == "student" and attempt.student_id != user_id:
        return jsonify({"error": "Forbidden."}), 403

    return jsonify({"quiz_attempt": attempt.to_dict()}), 200
