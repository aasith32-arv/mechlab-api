from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import progress_controller as ctrl
from app.middleware import roles_required

progress_bp = Blueprint("progress", __name__, url_prefix="/api/progress")


@progress_bp.get("/my")
@jwt_required()
@roles_required("student")
def my_progress():
    return ctrl.get_my_progress()


@progress_bp.get("/my/pdf")
@jwt_required()
@roles_required("student")
def my_progress_pdf():
    return ctrl.export_my_progress_pdf()


@progress_bp.get("/students")
@jwt_required()
@roles_required("instructor", "admin")
def students_progress():
    return ctrl.get_students_progress()


@progress_bp.get("/export")
@jwt_required()
@roles_required("instructor", "admin")
def export_progress():
    return ctrl.export_progress_csv()
