import secrets
from datetime import datetime, timedelta

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from app.extensions import bcrypt, db
from app.models import PasswordResetToken, User
from app.utils.audit import log_audit
from app.utils.security import role_required


auth_bp = Blueprint("auth", __name__)

MAX_FAILED_ATTEMPTS = 5
LOCK_WINDOW_MINUTES = 15


def _is_locked(user: User) -> bool:
    if user.failed_logins < MAX_FAILED_ATTEMPTS or not user.last_failed_login:
        return False
    return user.last_failed_login >= datetime.utcnow() - timedelta(minutes=LOCK_WINDOW_MINUTES)


@auth_bp.post("/register")
def register():
    payload = request.get_json() or {}
    required = ["full_name", "email", "password", "role"]
    missing = [field for field in required if not payload.get(field)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    role = payload["role"].lower()
    if role not in {"admin", "dentist", "receptionist"}:
        return jsonify({"error": "Invalid role"}), 400

    existing = User.query.filter_by(email=payload["email"].lower()).first()
    if existing:
        return jsonify({"error": "Email already registered"}), 409

    if role == "admin" and User.query.filter_by(role="admin").first() is not None:
        return jsonify({"error": "Admin registration is restricted"}), 403

    user = User(
        full_name=payload["full_name"],
        email=payload["email"].lower(),
        role=role,
        password_hash=bcrypt.generate_password_hash(payload["password"]).decode("utf-8"),
    )
    db.session.add(user)
    db.session.commit()

    log_audit(user.id, "user_registered", "users", user.id, {"role": role})
    return jsonify({"message": "Registration successful", "user": user.to_dict()}), 201


@auth_bp.post("/login")
def login():
    payload = request.get_json() or {}
    email = (payload.get("email") or "").lower()
    password = payload.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    if _is_locked(user):
        log_audit(user.id, "login_blocked", "auth", user.id, {"reason": "failed_login_lock"})
        return jsonify({"error": "Account temporarily locked due to failed login attempts"}), 423

    if not user.is_active or not bcrypt.check_password_hash(user.password_hash, password):
        user.failed_logins += 1
        user.last_failed_login = datetime.utcnow()
        db.session.commit()
        log_audit(user.id, "login_failed", "auth", user.id, {"failed_logins": user.failed_logins})
        return jsonify({"error": "Invalid credentials"}), 401

    user.failed_logins = 0
    user.last_failed_login = None
    user.last_login = datetime.utcnow()
    db.session.commit()

    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    log_audit(user.id, "login_success", "auth", user.id)

    return jsonify({"token": token, "user": user.to_dict()})


@auth_bp.post("/forgot-password")
def forgot_password():
    payload = request.get_json() or {}
    email = (payload.get("email") or "").lower()
    user = User.query.filter_by(email=email).first()

    if not user:
        return jsonify({"message": "If the account exists, a reset link has been generated."}), 200

    token = secrets.token_urlsafe(32)
    reset = PasswordResetToken(
        user_id=user.id,
        token=token,
        expires_at=PasswordResetToken.new_expiry(30),
    )
    db.session.add(reset)
    db.session.commit()

    log_audit(user.id, "password_reset_requested", "auth", user.id)
    return jsonify(
        {
            "message": "Password reset token generated. Integrate with email in production.",
            "reset_token": token,
            "expires_in_minutes": 30,
        }
    )


@auth_bp.post("/reset-password")
def reset_password():
    payload = request.get_json() or {}
    token = payload.get("token")
    new_password = payload.get("new_password")
    if not token or not new_password:
        return jsonify({"error": "Token and new_password are required"}), 400

    reset = PasswordResetToken.query.filter_by(token=token, used=False).first()
    if not reset or reset.expires_at < datetime.utcnow():
        return jsonify({"error": "Invalid or expired token"}), 400

    user = User.query.get(reset.user_id)
    user.password_hash = bcrypt.generate_password_hash(new_password).decode("utf-8")
    reset.used = True
    db.session.commit()

    log_audit(user.id, "password_reset_completed", "auth", user.id)
    return jsonify({"message": "Password reset successful"})


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())


@auth_bp.get("/activity")
@jwt_required()
@role_required("admin")
def activity():
    from app.models import AuditLog

    logs = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(100).all()
    return jsonify([log.to_dict() for log in logs])
