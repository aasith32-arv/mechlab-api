from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.models.progress_record_model import ProgressRecord
from app.models.lab_module_model import LabModule
from app.models.user_model import User
from app.utils.csv_utils import rows_to_csv_response
from app.utils.pdf_utils import document_pdf_response, table_pdf_response


def get_my_progress():
    student_id = int(get_jwt_identity())
    records = ProgressRecord.query.filter_by(student_id=student_id).all()
    enriched = []
    for r in records:
        data = r.to_dict()
        module = LabModule.query.get(r.lab_module_id)
        data["module_name"] = module.name if module else None
        enriched.append(data)
    return jsonify({"progress_records": enriched}), 200


def get_students_progress():
    module_id = request.args.get("module_id")
    student_id = request.args.get("student_id")

    query = ProgressRecord.query
    if module_id:
        query = query.filter_by(lab_module_id=int(module_id))
    if student_id:
        query = query.filter_by(student_id=int(student_id))

    records = query.all()
    enriched = []
    for r in records:
        data = r.to_dict()
        student = User.query.get(r.student_id)
        module = LabModule.query.get(r.lab_module_id)
        data["student_name"] = student.full_name if student else None
        data["module_name"] = module.name if module else None
        enriched.append(data)
    return jsonify({"progress_records": enriched}), 200


def export_my_progress_pdf():
    student_id = int(get_jwt_identity())
    student = User.query.get(student_id)
    records = ProgressRecord.query.filter_by(student_id=student_id).all()
    lines = []
    for r in records:
        module = LabModule.query.get(r.lab_module_id)
        lines.append(
            f"{module.name if module else r.lab_module_id}: "
            f"{r.experiments_done}/{r.experiments_total} experiments, avg {r.avg_score:.1f}, quizzes passed {r.quizzes_passed}"
        )
    sections = [
        {"heading": "Student", "lines": [student.full_name if student else str(student_id)]},
        {"heading": "Module Progress", "lines": lines or ["No progress recorded yet."]},
    ]
    return document_pdf_response("my_progress.pdf", "Student Progress Report", sections)


def export_progress_csv():
    fmt = request.args.get("format", "csv")
    headers = ["student", "module", "experiments_done", "experiments_total", "avg_score", "quizzes_passed", "last_activity_at"]
    rows = []
    for r in ProgressRecord.query.order_by(ProgressRecord.id).all():
        student = User.query.get(r.student_id)
        module = LabModule.query.get(r.lab_module_id)
        rows.append([
            student.full_name if student else r.student_id,
            module.name if module else r.lab_module_id,
            r.experiments_done,
            r.experiments_total,
            round(r.avg_score, 2),
            r.quizzes_passed,
            r.last_activity_at.isoformat() if r.last_activity_at else "",
        ])
    if fmt == "pdf":
        return table_pdf_response("progress.pdf", "Student Progress Export", headers, rows)
    return rows_to_csv_response("progress.csv", headers, rows)
