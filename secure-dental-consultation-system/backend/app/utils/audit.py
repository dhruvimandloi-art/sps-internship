from app.extensions import db
from app.models import AuditLog
from app.utils.security import client_metadata


def log_audit(user_id, action, resource_type, resource_id=None, details=None):
    ip, user_agent = client_metadata()
    entry = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        ip_address=ip,
        user_agent=user_agent,
        details=details or {},
    )
    db.session.add(entry)
    db.session.commit()
    return entry
