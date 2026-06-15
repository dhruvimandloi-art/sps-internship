from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.models import AuditLog, Consultation, OCRRecord, Patient, Prescription


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/")
@jwt_required()
def get_dashboard():
    total_patients = Patient.query.count()
    total_consultations = Consultation.query.count()
    total_prescriptions = Prescription.query.count()
    total_ocr_docs = OCRRecord.query.count()

    recent_activity = [
        {
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "created_at": log.created_at.isoformat(),
            "user_id": log.user_id,
        }
        for log in AuditLog.query.order_by(AuditLog.created_at.desc()).limit(12).all()
    ]

    return jsonify(
        {
            "total_patients": total_patients,
            "total_consultations": total_consultations,
            "total_prescriptions": total_prescriptions,
            "total_ocr_documents": total_ocr_docs,
            "recent_activities": recent_activity,
        }
    )
