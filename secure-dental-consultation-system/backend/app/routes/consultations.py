from datetime import date

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required

from app.extensions import db
from app.models import Consultation, Patient
from app.utils.audit import log_audit
from app.utils.security import role_required


consultations_bp = Blueprint("consultations", __name__)


@consultations_bp.post("/")
@jwt_required()
@role_required("admin", "dentist")
def create_consultation():
    payload = request.get_json() or {}
    required = ["patient_id", "symptoms", "diagnosis", "treatment_plan"]
    missing = [field for field in required if not payload.get(field)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    Patient.query.get_or_404(payload["patient_id"])
    claims = get_jwt()
    user_id = int(get_jwt_identity())

    consultation = Consultation(
        patient_id=int(payload["patient_id"]),
        dentist_id=user_id,
        symptoms=payload["symptoms"],
        diagnosis=payload["diagnosis"],
        treatment_plan=payload["treatment_plan"],
        notes=payload.get("notes"),
        follow_up_date=date.fromisoformat(payload["follow_up_date"])
        if payload.get("follow_up_date")
        else None,
    )
    db.session.add(consultation)
    db.session.commit()

    log_audit(user_id, "consultation_created", "consultations", consultation.id, {"role": claims.get("role")})
    return jsonify(consultation.to_dict()), 201


@consultations_bp.put("/<int:consultation_id>")
@jwt_required()
@role_required("admin", "dentist")
def update_consultation(consultation_id):
    consultation = Consultation.query.get_or_404(consultation_id)
    payload = request.get_json() or {}

    consultation.symptoms = payload.get("symptoms", consultation.symptoms)
    consultation.diagnosis = payload.get("diagnosis", consultation.diagnosis)
    consultation.treatment_plan = payload.get("treatment_plan", consultation.treatment_plan)
    consultation.notes = payload.get("notes", consultation.notes)
    if payload.get("follow_up_date"):
        consultation.follow_up_date = date.fromisoformat(payload["follow_up_date"])

    db.session.commit()
    log_audit(int(get_jwt_identity()), "consultation_updated", "consultations", consultation.id)
    return jsonify(consultation.to_dict())


@consultations_bp.get("/patient/<int:patient_id>")
@jwt_required()
def consultation_history(patient_id):
    consultations = (
        Consultation.query.filter_by(patient_id=patient_id)
        .order_by(Consultation.created_at.desc())
        .all()
    )
    return jsonify([consultation.to_dict() for consultation in consultations])
