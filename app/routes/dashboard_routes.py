from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import dashboard_controller as ctrl

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/me")


@dashboard_bp.get("/dashboard")
@jwt_required()
def dashboard():
    return ctrl.get_dashboard()


@dashboard_bp.get("/dashboard/pdf")
@jwt_required()
def dashboard_pdf():
    return ctrl.export_dashboard_pdf()
