import json
import os
from datetime import datetime

from flask import Blueprint, current_app, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from app.extensions import db
from app.models import Prescription
from app.utils.audit import log_audit
from app.utils.security import allowed_file, role_required, sanitize_filename


prescriptions_bp = Blueprint("prescriptions", __name__)


def _build_pdf_path(prescription_id: int) -> str:
    return os.path.join(current_app.config["UPLOAD_FOLDER"], "pdf", f"prescription_{prescription_id}.pdf")


def _generate_pdf(record: Prescription) -> str:
    path = _build_pdf_path(record.id)
    c = canvas.Canvas(path, pagesize=A4)
    y = 800

    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Dental Prescription")
    y -= 30

    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Prescription ID: {record.id}")
    y -= 18
    c.drawString(50, y, f"Patient ID: {record.patient_id}")
    y -= 18
    c.drawString(50, y, f"Dentist ID: {record.dentist_id}")
    y -= 18
    c.drawString(50, y, f"Issued At: {datetime.utcnow().isoformat()}Z")
    y -= 24

    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Medicines")
    y -= 18
    c.setFont("Helvetica", 10)
    for medicine in record.medicines:
        line = f"- {medicine.get('name', 'N/A')} ({medicine.get('dosage', 'N/A')}) for {medicine.get('duration', 'N/A')}"
        c.drawString(55, y, line[:100])
        y -= 16

    y -= 10
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Instructions")
    y -= 18
    c.setFont("Helvetica", 10)
    for line in (record.instructions or "").splitlines()[:12]:
        c.drawString(55, y, line[:100])
        y -= 15

    c.save()
    return path


@prescriptions_bp.post("/")
@jwt_required()
@role_required("admin", "dentist")
def create_digital_prescription():
    payload = request.get_json() or {}
    required = ["patient_id", "medicines"]
    missing = [field for field in required if not payload.get(field)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    medicines = payload["medicines"]
    if isinstance(medicines, str):
        medicines = json.loads(medicines)

    record = Prescription(
        patient_id=int(payload["patient_id"]),
        consultation_id=payload.get("consultation_id"),
        dentist_id=int(get_jwt_identity()),
        medicines=medicines,
        instructions=payload.get("instructions", ""),
    )
    db.session.add(record)
    db.session.commit()

    record.pdf_path = _generate_pdf(record)
    db.session.commit()

    log_audit(int(get_jwt_identity()), "prescription_created", "prescriptions", record.id)
    return jsonify(record.to_dict()), 201


@prescriptions_bp.post("/upload")
@jwt_required()
@role_required("admin", "dentist", "receptionist")
def upload_handwritten_prescription():
    patient_id = request.form.get("patient_id")
    if not patient_id:
        return jsonify({"error": "patient_id is required"}), 400

    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"error": "No file uploaded"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    safe_name = sanitize_filename(file.filename)
    file_path = os.path.join(current_app.config["UPLOAD_FOLDER"], "prescriptions", safe_name)
    file.save(file_path)

    record = Prescription(
        patient_id=int(patient_id),
        consultation_id=request.form.get("consultation_id"),
        dentist_id=int(get_jwt_identity()),
        medicines=[],
        instructions=request.form.get("instructions", "Uploaded handwritten prescription"),
        uploaded_file_path=file_path,
    )

    db.session.add(record)
    db.session.commit()

    log_audit(int(get_jwt_identity()), "prescription_uploaded", "prescriptions", record.id)
    return jsonify(record.to_dict()), 201


@prescriptions_bp.get("/")
@jwt_required()
def list_prescriptions():
    rows = Prescription.query.order_by(Prescription.created_at.desc()).all()
    return jsonify([row.to_dict() for row in rows])


@prescriptions_bp.get("/<int:prescription_id>/pdf")
@jwt_required()
def download_pdf(prescription_id):
    row = Prescription.query.get_or_404(prescription_id)
    if not row.pdf_path or not os.path.exists(row.pdf_path):
        return jsonify({"error": "PDF not available"}), 404
    return send_file(row.pdf_path, as_attachment=True)
