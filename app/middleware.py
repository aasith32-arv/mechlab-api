from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt


def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get("role") not in roles:
                return jsonify({"error": "Forbidden."}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def owner_or_roles(owner_id, *roles):
    claims = get_jwt()
    user_id = int(claims.get("sub", 0))
    if claims.get("role") in roles or user_id == owner_id:
        return True
    return False
