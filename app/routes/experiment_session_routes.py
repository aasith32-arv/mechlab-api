from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import experiment_session_controller as ctrl
from app.middleware import roles_required

sessions_bp = Blueprint("sessions", __name__, url_prefix="/api/sessions")


@sessions_bp.post("")
@jwt_required()
@roles_required("student")
def start_session():
    return ctrl.start_session()


@sessions_bp.get("/my")
@jwt_required()
@roles_required("student")
def my_sessions():
    return ctrl.get_my_sessions()


@sessions_bp.get("/export")
@jwt_required()
@roles_required("instructor", "admin")
def export_sessions():
    return ctrl.export_sessions_csv()


@sessions_bp.get("")
@jwt_required()
@roles_required("instructor", "admin")
def all_sessions():
    return ctrl.get_all_sessions()


@sessions_bp.get("/<int:session_id>")
@jwt_required()
def get_session(session_id):
    return ctrl.get_session(session_id)


@sessions_bp.post("/<int:session_id>/steps")
@jwt_required()
@roles_required("student")
def submit_step(session_id):
    return ctrl.submit_session_step(session_id)


@sessions_bp.post("/<int:session_id>/complete")
@jwt_required()
@roles_required("student")
def complete_session(session_id):
    return ctrl.complete_session(session_id)


@sessions_bp.patch("/<int:session_id>/abandon")
@jwt_required()
@roles_required("student")
def abandon_session(session_id):
    return ctrl.abandon_session(session_id)


@sessions_bp.get("/<int:session_id>/pdf")
@jwt_required()
def session_pdf(session_id):
    return ctrl.export_session_pdf(session_id)
