from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.extensions import db
from app.middleware import owner_or_roles
from app.models.quiz_model import Quiz
from app.models.quiz_question_model import QuizQuestion
from app.models.lab_module_model import LabModule


def _validate_quiz_payload(data, quiz_id=None):
    errors = []
    if not quiz_id:
        if not data.get("lab_module_id"):
            errors.append("lab_module_id is required.")
        if not data.get("title"):
            errors.append("title is required.")
    if "lab_module_id" in data and not LabModule.query.get(data["lab_module_id"]):
        errors.append("lab_module_id not found.")
    return errors


def create_quiz():
    data = request.get_json(silent=True) or {}
    errors = _validate_quiz_payload(data)
    if errors:
        return jsonify({"errors": errors}), 400

    instructor_id = int(get_jwt_identity())
    try:
        quiz = Quiz(
            lab_module_id=data["lab_module_id"],
            instructor_id=instructor_id,
            title=data["title"].strip(),
            description=data.get("description"),
            time_limit_mins=data.get("time_limit_mins"),
            pass_score=int(data.get("pass_score", 60)),
            is_published=bool(data.get("is_published", False)),
        )
        db.session.add(quiz)
        db.session.commit()
        return jsonify({"message": "Quiz created.", "quiz": quiz.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def get_quizzes():
    module_id = request.args.get("module_id")
    claims = get_jwt()
    role = claims.get("role")

    query = Quiz.query
    if role == "student":
        query = query.filter_by(is_published=True)
    if module_id:
        query = query.filter_by(lab_module_id=int(module_id))

    quizzes = query.order_by(Quiz.created_at.desc()).all()
    return jsonify({"quizzes": [q.to_dict() for q in quizzes]}), 200


def get_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return jsonify({"error": "Quiz not found."}), 404

    claims = get_jwt()
    role = claims.get("role")
    hide_answers = role == "student"
    if role == "student" and not quiz.is_published:
        return jsonify({"error": "Quiz not found."}), 404

    return jsonify({"quiz": quiz.to_dict(include_questions=True, hide_answers=hide_answers)}), 200


def update_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return jsonify({"error": "Quiz not found."}), 404
    if not owner_or_roles(quiz.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    errors = _validate_quiz_payload(data, quiz_id)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        for field in ("lab_module_id", "title", "description", "time_limit_mins", "pass_score"):
            if field in data and data[field] is not None:
                setattr(quiz, field, int(data[field]) if field in ("lab_module_id", "time_limit_mins", "pass_score") else data[field])
        if "is_published" in data:
            quiz.is_published = bool(data["is_published"])
        db.session.commit()
        return jsonify({"message": "Quiz updated.", "quiz": quiz.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def delete_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return jsonify({"error": "Quiz not found."}), 404
    if not owner_or_roles(quiz.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    try:
        db.session.delete(quiz)
        db.session.commit()
        return jsonify({"message": "Quiz deleted."}), 200
    except Exception:
        db.session.rollback()
        raise


VALID_Q_TYPES = {"multiple_choice", "true_false", "short_answer"}


def add_quiz_question(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return jsonify({"error": "Quiz not found."}), 404
    if not owner_or_roles(quiz.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    errors = []
    if not data.get("question_text"):
        errors.append("question_text is required.")
    if not data.get("question_type"):
        errors.append("question_type is required.")
    elif data.get("question_type") not in VALID_Q_TYPES:
        errors.append("Invalid question_type.")
    if not data.get("correct_answer"):
        errors.append("correct_answer is required.")
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        question = QuizQuestion(
            quiz_id=quiz_id,
            question_text=data["question_text"],
            question_type=data["question_type"],
            options=data.get("options"),
            correct_answer=data["correct_answer"],
            points=int(data.get("points", 1)),
            order_index=int(data.get("order_index", quiz.questions.count())),
        )
        db.session.add(question)
        db.session.commit()
        return jsonify({"message": "Question added.", "question": question.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def update_quiz_question(question_id):
    question = QuizQuestion.query.get(question_id)
    if not question:
        return jsonify({"error": "Question not found."}), 404
    if not owner_or_roles(question.quiz.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    try:
        for field in ("question_text", "question_type", "options", "correct_answer", "points", "order_index"):
            if field in data and data[field] is not None:
                setattr(question, field, int(data[field]) if field in ("points", "order_index") else data[field])
        db.session.commit()
        return jsonify({"message": "Question updated.", "question": question.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def delete_quiz_question(question_id):
    question = QuizQuestion.query.get(question_id)
    if not question:
        return jsonify({"error": "Question not found."}), 404
    if not owner_or_roles(question.quiz.instructor_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    try:
        db.session.delete(question)
        db.session.commit()
        return jsonify({"message": "Question deleted."}), 200
    except Exception:
        db.session.rollback()
        raise
