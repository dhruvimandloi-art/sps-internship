import os

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models import OCRRecord
from app.utils.audit import log_audit
from app.utils.ocr import extract_text
from app.utils.security import allowed_file, role_required, sanitize_filename


ocr_bp = Blueprint("ocr", __name__)


@ocr_bp.post("/upload")
@jwt_required()
@role_required("admin", "dentist", "receptionist")
def upload_ocr_document():
    source_type = request.form.get("source_type", "report")
    patient_id = request.form.get("patient_id")

    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"error": "No file uploaded"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file format"}), 400

    safe_name = sanitize_filename(file.filename)
    file_path = os.path.join(current_app.config["UPLOAD_FOLDER"], "ocr", safe_name)
    file.save(file_path)

    if file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "PDF OCR preprocessing requires conversion to image first"}), 400

    text = extract_text(file_path)

    record = OCRRecord(
        patient_id=int(patient_id) if patient_id else None,
        source_type=source_type,
        file_path=file_path,
        extracted_text=text,
        created_by=int(get_jwt_identity()),
    )
    db.session.add(record)
    db.session.commit()

    log_audit(int(get_jwt_identity()), "ocr_processed", "ocr_records", record.id)
    return jsonify(record.to_dict()), 201


@ocr_bp.get("/")
@jwt_required()
def list_ocr_records():
    rows = OCRRecord.query.order_by(OCRRecord.created_at.desc()).all()
    return jsonify([row.to_dict() for row in rows])
