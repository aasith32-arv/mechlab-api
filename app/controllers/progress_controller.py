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
