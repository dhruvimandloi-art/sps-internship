import uuid

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models import Patient
from app.utils.audit import log_audit
from app.utils.security import role_required


patients_bp = Blueprint("patients", __name__)


@patients_bp.get("/")
@jwt_required()
def list_patients():
    patients = Patient.query.order_by(Patient.created_at.desc()).all()
    return jsonify([patient.to_dict() for patient in patients])


@patients_bp.get("/<int:patient_id>")
@jwt_required()
def get_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return jsonify(patient.to_dict())


@patients_bp.post("/")
@jwt_required()
@role_required("admin", "dentist", "receptionist")
def create_patient():
    payload = request.get_json() or {}
    required = ["name", "age", "gender"]
    missing = [field for field in required if not payload.get(field)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    patient = Patient(
        patient_code=payload.get("patient_id") or f"PAT-{uuid.uuid4().hex[:8].upper()}",
        name=payload["name"],
        age=int(payload["age"]),
        gender=payload["gender"],
        created_by=int(get_jwt_identity()),
    )
    patient.set_sensitive_fields(payload)

    db.session.add(patient)
    db.session.commit()

    log_audit(int(get_jwt_identity()), "patient_created", "patients", patient.id)
    return jsonify(patient.to_dict()), 201


@patients_bp.put("/<int:patient_id>")
@jwt_required()
@role_required("admin", "dentist", "receptionist")
def update_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    payload = request.get_json() or {}

    patient.name = payload.get("name", patient.name)
    patient.age = int(payload.get("age", patient.age))
    patient.gender = payload.get("gender", patient.gender)
    patient.set_sensitive_fields(payload)

    db.session.commit()
    log_audit(int(get_jwt_identity()), "patient_updated", "patients", patient.id)
    return jsonify(patient.to_dict())


@patients_bp.delete("/<int:patient_id>")
@jwt_required()
@role_required("admin")
def delete_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    db.session.delete(patient)
    db.session.commit()

    log_audit(int(get_jwt_identity()), "patient_deleted", "patients", patient_id)
    return jsonify({"message": "Patient deleted"})
