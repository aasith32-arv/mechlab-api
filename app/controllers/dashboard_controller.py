from flask import jsonify
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.models.user_model import User
from app.models.lab_module_model import LabModule
from app.models.experiment_model import Experiment
from app.models.experiment_session_model import ExperimentSession
from app.models.quiz_model import Quiz
from app.models.quiz_attempt_model import QuizAttempt
from app.models.assignment_model import Assignment
from app.models.progress_record_model import ProgressRecord
from app.utils.pdf_utils import document_pdf_response


def get_dashboard():
    user_id = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get("role")

    if role == "student":
        sessions = ExperimentSession.query.filter_by(student_id=user_id).count()
        completed = ExperimentSession.query.filter_by(student_id=user_id, status="completed").count()
        attempts = QuizAttempt.query.filter_by(student_id=user_id).count()
        assignments = Assignment.query.filter_by(student_id=user_id, status="assigned").count()
        recent = ExperimentSession.query.filter_by(student_id=user_id).order_by(
            ExperimentSession.started_at.desc()
        ).limit(5).all()
        return jsonify({
            "dashboard": {
                "role": "student",
                "sessions_total": sessions,
                "sessions_completed": completed,
                "quiz_attempts": attempts,
                "pending_assignments": assignments,
                "recent_sessions": [s.to_dict() for s in recent],
            }
        }), 200

    if role == "instructor":
        modules = LabModule.query.filter_by(instructor_id=user_id).count()
        experiments = Experiment.query.filter_by(instructor_id=user_id).count()
        quizzes = Quiz.query.filter_by(instructor_id=user_id).count()
        assignments = Assignment.query.filter_by(instructor_id=user_id).count()
        recent = ExperimentSession.query.join(Experiment).filter(
            Experiment.instructor_id == user_id
        ).order_by(ExperimentSession.started_at.desc()).limit(5).all()
        return jsonify({
            "dashboard": {
                "role": "instructor",
                "modules": modules,
                "experiments": experiments,
                "quizzes": quizzes,
                "assignments": assignments,
                "recent_sessions": [s.to_dict() for s in recent],
            }
        }), 200

    users = User.query.count()
    modules = LabModule.query.count()
    experiments = Experiment.query.count()
    sessions = ExperimentSession.query.count()
    return jsonify({
        "dashboard": {
            "role": "admin",
            "users": users,
            "lab_modules": modules,
            "experiments": experiments,
            "sessions": sessions,
        }
    }), 200


def export_dashboard_pdf():
    user_id = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get("role")
    user = User.query.get(user_id)

    resp, status = get_dashboard()
    data = resp.get_json()["dashboard"]
    lines = [f"{k}: {v}" for k, v in data.items() if not isinstance(v, list)]
    if data.get("recent_sessions"):
        lines.append("Recent sessions:")
        for s in data["recent_sessions"]:
            lines.append(f"  Session #{s['id']} — {s['status']}")

    sections = [
        {"heading": "User", "lines": [f"{user.full_name} ({role})" if user else role]},
        {"heading": "Summary", "lines": lines},
    ]
    return document_pdf_response("dashboard.pdf", "Dashboard Summary", sections)
