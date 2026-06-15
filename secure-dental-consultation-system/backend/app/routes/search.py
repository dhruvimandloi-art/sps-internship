from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy import or_

from app.extensions import db
from app.models import Consultation, OCRRecord, Patient, Prescription


search_bp = Blueprint("search", __name__)


@search_bp.get("/")
@jwt_required()
def global_search():
    q = (request.args.get("q") or "").strip()
    if not q:
        return jsonify({"patients": [], "consultations": [], "prescriptions": [], "ocr_records": []})

    patients = Patient.query.filter(Patient.name.ilike(f"%{q}%")).limit(20).all()
    consultations = Consultation.query.filter(Consultation.diagnosis.ilike(f"%{q}%")).limit(20).all()

    prescriptions = Prescription.query.filter(
        or_(
            Prescription.instructions.ilike(f"%{q}%"),
            Prescription.medicines.cast(db.String).ilike(f"%{q}%"),
        )
    ).limit(20).all()

    ocr_records = OCRRecord.query.filter(OCRRecord.extracted_text.ilike(f"%{q}%")).limit(20).all()

    return jsonify(
        {
            "patients": [row.to_dict() for row in patients],
            "consultations": [row.to_dict() for row in consultations],
            "prescriptions": [row.to_dict() for row in prescriptions],
            "ocr_records": [row.to_dict() for row in ocr_records],
        }
    )
