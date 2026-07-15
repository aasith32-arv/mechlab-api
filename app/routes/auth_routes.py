from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import auth_controller as ctrl

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    return ctrl.register()


@auth_bp.post("/login")
def login():
    return ctrl.login()


@auth_bp.post("/logout")
@jwt_required()
def logout():
    return ctrl.logout()


@auth_bp.get("/profile")
@jwt_required()
def get_profile():
    return ctrl.get_profile()


@auth_bp.put("/profile")
@jwt_required()
def update_profile():
    return ctrl.update_profile()
