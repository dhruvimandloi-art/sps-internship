import os

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models import Report
from app.utils.audit import log_audit
from app.utils.security import allowed_file, role_required, sanitize_filename


reports_bp = Blueprint("reports", __name__)


@reports_bp.post("/upload")
@jwt_required()
@role_required("admin", "dentist", "receptionist")
def upload_report():
    patient_id = request.form.get("patient_id")
    report_type = request.form.get("report_type", "medical")

    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"error": "No file uploaded"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    safe_name = sanitize_filename(file.filename)
    file_path = os.path.join(current_app.config["UPLOAD_FOLDER"], "reports", safe_name)
    file.save(file_path)

    row = Report(
        patient_id=int(patient_id) if patient_id else None,
        uploaded_by=int(get_jwt_identity()),
        file_name=file.filename,
        file_path=file_path,
        report_type=report_type,
    )

    db.session.add(row)
    db.session.commit()

    log_audit(int(get_jwt_identity()), "report_uploaded", "reports", row.id, {"report_type": report_type})
    return jsonify({"id": row.id, "file_name": row.file_name, "file_path": row.file_path}), 201


@reports_bp.get("/")
@jwt_required()
def list_reports():
    rows = Report.query.order_by(Report.created_at.desc()).all()
    return jsonify(
        [
            {
                "id": row.id,
                "patient_id": row.patient_id,
                "uploaded_by": row.uploaded_by,
                "file_name": row.file_name,
                "file_path": row.file_path,
                "report_type": row.report_type,
                "created_at": row.created_at.isoformat(),
            }
            for row in rows
        ]
    )
