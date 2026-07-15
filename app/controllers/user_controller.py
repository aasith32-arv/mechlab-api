from flask import jsonify, request
from flask_jwt_extended import get_jwt

from app.extensions import db
from app.middleware import owner_or_roles
from app.models.user_model import User
from app.utils.csv_utils import rows_to_csv_response, parse_csv_file

VALID_PROGRAMS = {"mechanical", "automobile", "vocational"}
VALID_ROLES = {"admin", "instructor", "student"}


def _validate_user_payload(data, user_id=None):
    errors = []
    if not user_id:
        if not data.get("email"):
            errors.append("email is required.")
        if not data.get("full_name"):
            errors.append("full_name is required.")
    if "email" in data:
        existing = User.query.filter_by(email=data["email"].strip().lower()).first()
        if existing and existing.id != user_id:
            errors.append("email already exists.")
    if "role" in data and data["role"] not in VALID_ROLES:
        errors.append("Invalid role.")
    if "program" in data and data["program"] not in VALID_PROGRAMS:
        errors.append("Invalid program.")
    return errors


def get_users():
    q = request.args.get("q", "").strip()
    role = request.args.get("role")
    status = request.args.get("status")

    query = User.query
    if q:
        query = query.filter(
            (User.email.ilike(f"%{q}%")) | (User.full_name.ilike(f"%{q}%"))
        )
    if role:
        query = query.filter_by(role=role)
    if status == "active":
        query = query.filter_by(is_active=True)
    elif status == "inactive":
        query = query.filter_by(is_active=False)

    users = query.order_by(User.created_at.desc()).all()
    return jsonify({"users": [u.to_dict() for u in users]}), 200


def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404

    if not owner_or_roles(user_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403
    return jsonify({"user": user.to_dict()}), 200


def update_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404

    claims = get_jwt()
    if not owner_or_roles(user_id, "admin"):
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    errors = _validate_user_payload(data, user_id)
    if errors:
        return jsonify({"errors": errors}), 400

    try:
        if "email" in data:
            user.email = data["email"].strip().lower()
        if "full_name" in data:
            user.full_name = data["full_name"].strip()
        if "institution" in data:
            user.institution = data["institution"].strip()
        if "program" in data:
            user.program = data["program"]
        if "avatar_url" in data:
            user.avatar_url = data["avatar_url"]
        if "role" in data and claims.get("role") == "admin":
            user.role = data["role"]
        if "password" in data and data["password"]:
            user.set_password(data["password"])
        db.session.commit()
        return jsonify({"message": "User updated.", "user": user.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def patch_user_status(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404

    data = request.get_json(silent=True) or {}
    if "is_active" not in data:
        return jsonify({"errors": ["is_active is required."]}), 400

    try:
        user.is_active = bool(data["is_active"])
        db.session.commit()
        return jsonify({"message": "User status updated.", "user": user.to_dict()}), 200
    except Exception:
        db.session.rollback()
        raise


def delete_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404

    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({"message": "User deleted."}), 200
    except Exception:
        db.session.rollback()
        raise


def export_users_csv():
    headers = ["email", "full_name", "institution", "program", "role", "is_active", "created_at"]
    rows = [
        [u.email, u.full_name, u.institution, u.program, u.role, u.is_active, u.created_at.isoformat() if u.created_at else ""]
        for u in User.query.order_by(User.id).all()
    ]
    return rows_to_csv_response("users.csv", headers, rows)


def import_users_csv():
    rows, errors = parse_csv_file(request.files.get("file"), ["email", "full_name", "institution", "program", "password"])
    if errors:
        return jsonify({"errors": errors}), 400

    created = skipped = 0
    row_errors = []
    for i, row in enumerate(rows, start=2):
        email = row["email"].strip().lower()
        if User.query.filter_by(email=email).first():
            skipped += 1
            continue
        if row.get("program") not in VALID_PROGRAMS:
            row_errors.append({"row": i, "message": "Invalid program."})
            continue
        try:
            user = User(
                email=email,
                full_name=row["full_name"],
                institution=row["institution"],
                program=row["program"],
                role=row.get("role", "student") if row.get("role") in VALID_ROLES else "student",
            )
            user.set_password(row["password"])
            db.session.add(user)
            db.session.flush()
            created += 1
        except Exception as exc:
            db.session.rollback()
            row_errors.append({"row": i, "message": str(exc)})

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({"created": created, "skipped": skipped, "errors": row_errors}), 200
