from flask import jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, get_jwt

from app.extensions import db
from app.models.user_model import User


VALID_PROGRAMS = {"mechanical", "automobile", "vocational"}
VALID_ROLES = {"admin", "instructor", "student"}


def _validate_register_payload(data):
    errors = []
    if not data.get("email"):
        errors.append("email is required.")
    if not data.get("password"):
        errors.append("password is required.")
    if not data.get("full_name"):
        errors.append("full_name is required.")
    if not data.get("institution"):
        errors.append("institution is required.")
    if not data.get("program"):
        errors.append("program is required.")
    elif data.get("program") not in VALID_PROGRAMS:
        errors.append("Invalid program.")
    role = data.get("role", "student")
    if role not in VALID_ROLES:
        errors.append("Invalid role.")
    elif role != "student":
        errors.append("Only student self-registration is allowed.")
    return errors


def register():
    data = request.get_json(silent=True) or {}
    errors = _validate_register_payload(data)
    if errors:
        return jsonify({"errors": errors}), 400

    email = data["email"].strip().lower()
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered."}), 400

    try:
        user = User(
            email=email,
            full_name=data["full_name"].strip(),
            institution=data["institution"].strip(),
            program=data["program"],
            role="student",
        )
        user.set_password(data["password"])
        db.session.add(user)
        db.session.commit()
        token = create_access_token(
            identity=str(user.id),
            additional_claims={"role": user.role, "email": user.email},
        )
        return jsonify({"message": "Registration successful.", "access_token": token, "user": user.to_dict()}), 201
    except Exception:
        db.session.rollback()
        raise


def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or not password:
        return jsonify({"errors": ["email and password are required."]}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid credentials."}), 401
    if not user.is_active:
        return jsonify({"error": "Account is deactivated."}), 403

    token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role, "email": user.email},
    )
    return jsonify({"access_token": token, "user": user.to_dict()}), 200


def logout():
    return jsonify({"message": "Logged out successfully."}), 200


def get_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404
    return jsonify({"user": user.to_dict()}), 200


def update_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404

    data = request.get_json(silent=True) or {}
    errors = []
    if "full_name" in data and not data["full_name"]:
        errors.append("full_name cannot be empty.")
    if "institution" in data and not data["institution"]:
        errors.append("institution cannot be empty.")
    if "program" in data and data["program"] not in VALID_PROGRAMS:
        errors.append("Invalid program.")
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        if "full_name" in data:
            user.full_name = data["full_name"].strip()
        if "institution" in data:
            user.institution = data["institution"].strip()
        if "program" in data:
            user.program = data["program"]
        if "avatar_url" in data:
            user.avatar_url = data["avatar_url"]
        if "password" in data and data["password"]:
            user.set_password(data["password"])
        db.session.commit()
        return jsonify({"message": "Profile updated.", "user": user.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise
