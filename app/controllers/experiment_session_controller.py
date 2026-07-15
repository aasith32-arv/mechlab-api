from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.extensions import db
from app.middleware import owner_or_roles
from app.models.experiment_session_model import ExperimentSession
from app.models.session_step_model import SessionStep
from app.models.experiment_model import Experiment
from app.models.experiment_equipment_model import ExperimentEquipment
from app.models.assignment_model import Assignment
from app.models.user_model import User
from app.models.progress_record_model import ProgressRecord
from app.services import ai_service
from app.utils import utc_now
from app.utils.csv_utils import rows_to_csv_response
from app.utils.pdf_utils import document_pdf_response, table_pdf_response


def _update_progress(student_id, experiment):
    module_id = experiment.lab_module_id
    total = Experiment.query.filter_by(lab_module_id=module_id, is_published=True).count()
    completed = ExperimentSession.query.join(Experiment).filter(
        ExperimentSession.student_id == student_id,
        ExperimentSession.status == "completed",
        Experiment.lab_module_id == module_id,
    ).count()
    scores = [
        s.score for s in ExperimentSession.query.join(Experiment).filter(
            ExperimentSession.student_id == student_id,
            ExperimentSession.status == "completed",
            Experiment.lab_module_id == module_id,
            ExperimentSession.score.isnot(None),
        ).all()
    ]
    avg = sum(scores) / len(scores) if scores else 0.0

    record = ProgressRecord.query.filter_by(student_id=student_id, lab_module_id=module_id).first()
    if not record:
        record = ProgressRecord(student_id=student_id, lab_module_id=module_id)
        db.session.add(record)
    record.experiments_total = total
    record.experiments_done = completed
    record.avg_score = avg
    record.last_activity_at = utc_now()


def start_session():
    data = request.get_json(silent=True) or {}
    if not data.get("experiment_id"):
        return jsonify({"errors": ["experiment_id is required."]}), 400

    student_id = int(get_jwt_identity())
    experiment = Experiment.query.get(data["experiment_id"])
    if not experiment or not experiment.is_published:
        return jsonify({"error": "Experiment not found."}), 404

    assignment_id = data.get("assignment_id")
    if assignment_id:
        assignment = Assignment.query.filter_by(id=assignment_id, student_id=student_id).first()
        if not assignment:
            return jsonify({"error": "Assignment not found."}), 404
        assignment.status = "in_progress"

    try:
        session = ExperimentSession(
            student_id=student_id,
            experiment_id=experiment.id,
            assignment_id=assignment_id,
            status="in_progress",
        )
        db.session.add(session)
        db.session.commit()
        return jsonify({"message": "Session started.", "session": session.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def get_my_sessions():
    student_id = int(get_jwt_identity())
    status = request.args.get("status")
    module_id = request.args.get("module_id")

    query = ExperimentSession.query.filter_by(student_id=student_id)
    if status:
        query = query.filter_by(status=status)
    if module_id:
        query = query.join(Experiment).filter(Experiment.lab_module_id == int(module_id))

    sessions = query.order_by(ExperimentSession.started_at.desc()).all()
    return jsonify({"sessions": [s.to_dict() for s in sessions]}), 200


def get_all_sessions():
    student_id = request.args.get("student_id")
    experiment_id = request.args.get("experiment_id")

    query = ExperimentSession.query
    if student_id:
        query = query.filter_by(student_id=int(student_id))
    if experiment_id:
        query = query.filter_by(experiment_id=int(experiment_id))

    sessions = query.order_by(ExperimentSession.started_at.desc()).all()
    return jsonify({"sessions": [s.to_dict(include_steps=True) for s in sessions]}), 200


def get_session(session_id):
    session = ExperimentSession.query.get(session_id)
    if not session:
        return jsonify({"error": "Session not found."}), 404

    claims = get_jwt()
    role = claims.get("role")
    user_id = int(get_jwt_identity())
    if role == "student" and session.student_id != user_id:
        return jsonify({"error": "Forbidden."}), 403

    return jsonify({"session": session.to_dict(include_steps=True)}), 200


def submit_session_step(session_id):
    session = ExperimentSession.query.get(session_id)
    if not session:
        return jsonify({"error": "Session not found."}), 404

    user_id = int(get_jwt_identity())
    if session.student_id != user_id:
        return jsonify({"error": "Forbidden."}), 403
    if session.status != "in_progress":
        return jsonify({"error": "Session is not in progress."}), 400

    data = request.get_json(silent=True) or {}
    if not data.get("action_description"):
        return jsonify({"errors": ["action_description is required."]}), 400

    next_step = session.steps.count() + 1
    if SessionStep.query.filter_by(experiment_session_id=session_id, step_number=next_step).first():
        return jsonify({"error": "Step already submitted."}), 400

    equipment_link = None
    if data.get("experiment_equipment_id"):
        equipment_link = ExperimentEquipment.query.get(data["experiment_equipment_id"])

    prior = [
        f"Step {s.step_number}: {s.action_description} — {'correct' if s.is_correct else 'incorrect'}"
        for s in session.steps.order_by(SessionStep.step_number)
    ]
    experiment = session.experiment
    analysis = ai_service.analyze_step(
        experiment,
        equipment_link,
        data["action_description"],
        data.get("student_input"),
        prior,
    )

    ai_failed = analysis is None
    if ai_failed:
        analysis = {
            "ai_feedback": "AI unavailable.",
            "is_correct": None,
            "score_awarded": None,
            "expected_outcome": None,
        }

    try:
        step = SessionStep(
            experiment_session_id=session_id,
            experiment_equipment_id=data.get("experiment_equipment_id"),
            step_number=next_step,
            action_description=data["action_description"],
            student_input=data.get("student_input"),
            expected_outcome=analysis.get("expected_outcome"),
            ai_feedback=analysis.get("ai_feedback"),
            is_correct=analysis.get("is_correct"),
            score_awarded=analysis.get("score_awarded"),
            completed_at=utc_now(),
        )
        db.session.add(step)
        db.session.commit()
        if ai_failed and not ai_service.is_mock_mode():
            return jsonify({"error": "AI analysis failed.", "step": step.to_dict()}), 502
        return jsonify({"message": "Step submitted.", "step": step.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def complete_session(session_id):
    session = ExperimentSession.query.get(session_id)
    if not session:
        return jsonify({"error": "Session not found."}), 404

    user_id = int(get_jwt_identity())
    if session.student_id != user_id:
        return jsonify({"error": "Forbidden."}), 403
    if session.status != "in_progress":
        return jsonify({"error": "Session is not in progress."}), 400

    steps = list(session.steps.order_by(SessionStep.step_number))
    total_score = sum(s.score_awarded or 0 for s in steps)
    max_score = session.experiment.max_score if session.experiment else 100
    session.score = min(total_score, max_score)
    session.ai_summary = ai_service.generate_session_summary(session, steps)
    session.status = "completed"
    session.completed_at = utc_now()

    if session.assignment_id:
        assignment = Assignment.query.get(session.assignment_id)
        if assignment:
            assignment.status = "completed"

    try:
        _update_progress(session.student_id, session.experiment)
        db.session.commit()
        return jsonify({"message": "Session completed.", "session": session.to_dict(include_steps=True)}), 200
    except Exception:
        db.session.rollback()
        raise


def abandon_session(session_id):
    session = ExperimentSession.query.get(session_id)
    if not session:
        return jsonify({"error": "Session not found."}), 404

    user_id = int(get_jwt_identity())
    if session.student_id != user_id:
        return jsonify({"error": "Forbidden."}), 403

    try:
        session.status = "abandoned"
        db.session.commit()
        return jsonify({"message": "Session abandoned.", "session": session.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def export_session_pdf(session_id):
    session = ExperimentSession.query.get(session_id)
    if not session:
        return jsonify({"error": "Session not found."}), 404

    claims = get_jwt()
    user_id = int(get_jwt_identity())
    if claims.get("role") == "student" and session.student_id != user_id:
        return jsonify({"error": "Forbidden."}), 403

    experiment = session.experiment
    student = User.query.get(session.student_id)
    sections = [
        {"heading": "Session Info", "lines": [
            f"Student: {student.full_name if student else session.student_id}",
            f"Experiment: {experiment.title if experiment else session.experiment_id}",
            f"Status: {session.status}",
            f"Score: {session.score}",
        ]},
        {"heading": "AI Summary", "lines": [session.ai_summary or "N/A"]},
    ]
    step_lines = []
    for step in session.steps.order_by(SessionStep.step_number):
        step_lines.append(
            f"Step {step.step_number}: {step.action_description} | Score: {step.score_awarded} | Feedback: {step.ai_feedback}"
        )
    sections.append({"heading": "Steps", "lines": step_lines or ["No steps recorded."]})

    return document_pdf_response(f"session_{session_id}.pdf", "Experiment Session Report", sections)


def export_sessions_csv():
    fmt = request.args.get("format", "csv")
    headers = ["student", "experiment", "module", "status", "score", "started_at", "completed_at"]
    rows = []
    for s in ExperimentSession.query.order_by(ExperimentSession.id).all():
        student = User.query.get(s.student_id)
        experiment = s.experiment
        module = experiment.lab_module.name if experiment and experiment.lab_module else ""
        rows.append([
            student.full_name if student else s.student_id,
            experiment.title if experiment else s.experiment_id,
            module,
            s.status,
            s.score or "",
            s.started_at.isoformat() if s.started_at else "",
            s.completed_at.isoformat() if s.completed_at else "",
        ])
    if fmt == "pdf":
        return table_pdf_response("sessions.pdf", "Class Session Log", headers, rows)
    return rows_to_csv_response("sessions.csv", headers, rows)
