import os
import re
import uuid
from datetime import datetime
from functools import wraps

from flask import jsonify, request
from flask_jwt_extended import get_jwt


ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}


def allowed_file(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def sanitize_filename(filename: str) -> str:
    filename = re.sub(r"[^A-Za-z0-9_.-]", "_", filename)
    return f"{uuid.uuid4().hex}_{filename}"


def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            user_role = claims.get("role")
            if user_role not in roles:
                return jsonify({"error": "Forbidden: insufficient permissions"}), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def client_metadata() -> tuple[str, str]:
    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "unknown")
    agent = request.user_agent.string or "unknown"
    return ip, agent


def utcnow() -> datetime:
    return datetime.utcnow()


def ensure_upload_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)
