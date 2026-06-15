from datetime import datetime, timedelta

from sqlalchemy import JSON

from app.extensions import db
from app.utils.crypto import decrypt_value, encrypt_value


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class User(TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(32), nullable=False, default="receptionist")
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    failed_logins = db.Column(db.Integer, default=0, nullable=False)
    last_failed_login = db.Column(db.DateTime, nullable=True)
    last_login = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "last_login": self.last_login.isoformat() if self.last_login else None,
            "created_at": self.created_at.isoformat(),
        }


class PasswordResetToken(db.Model):
    __tablename__ = "password_reset_tokens"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token = db.Column(db.String(128), unique=True, nullable=False, index=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    @staticmethod
    def new_expiry(minutes: int = 30) -> datetime:
        return datetime.utcnow() + timedelta(minutes=minutes)


class Patient(TimestampMixin, db.Model):
    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)
    patient_code = db.Column(db.String(40), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    phone_encrypted = db.Column(db.LargeBinary, nullable=True)
    email_encrypted = db.Column(db.LargeBinary, nullable=True)
    address_encrypted = db.Column(db.LargeBinary, nullable=True)
    medical_history_encrypted = db.Column(db.LargeBinary, nullable=True)
    dental_history_encrypted = db.Column(db.LargeBinary, nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    consultations = db.relationship("Consultation", backref="patient", cascade="all, delete-orphan")
    prescriptions = db.relationship("Prescription", backref="patient", cascade="all, delete-orphan")

    def set_sensitive_fields(self, payload: dict):
        if "phone_number" in payload and payload.get("phone_number") is not None:
            self.phone_encrypted = encrypt_value(payload.get("phone_number"))
        if "email" in payload and payload.get("email") is not None:
            self.email_encrypted = encrypt_value(payload.get("email"))
        if "address" in payload and payload.get("address") is not None:
            self.address_encrypted = encrypt_value(payload.get("address"))
        if "medical_history" in payload and payload.get("medical_history") is not None:
            self.medical_history_encrypted = encrypt_value(payload.get("medical_history"))
        if "dental_history" in payload and payload.get("dental_history") is not None:
            self.dental_history_encrypted = encrypt_value(payload.get("dental_history"))

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_code,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "phone_number": decrypt_value(self.phone_encrypted),
            "email": decrypt_value(self.email_encrypted),
            "address": decrypt_value(self.address_encrypted),
            "medical_history": decrypt_value(self.medical_history_encrypted),
            "dental_history": decrypt_value(self.dental_history_encrypted),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class Consultation(TimestampMixin, db.Model):
    __tablename__ = "consultations"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    dentist_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    symptoms = db.Column(db.Text, nullable=False)
    diagnosis = db.Column(db.Text, nullable=False, index=True)
    treatment_plan = db.Column(db.Text, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    follow_up_date = db.Column(db.Date, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "dentist_id": self.dentist_id,
            "symptoms": self.symptoms,
            "diagnosis": self.diagnosis,
            "treatment_plan": self.treatment_plan,
            "notes": self.notes,
            "follow_up_date": self.follow_up_date.isoformat() if self.follow_up_date else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class Prescription(TimestampMixin, db.Model):
    __tablename__ = "prescriptions"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    consultation_id = db.Column(db.Integer, db.ForeignKey("consultations.id", ondelete="SET NULL"), nullable=True)
    dentist_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    medicines = db.Column(JSON, nullable=False, default=list)
    instructions = db.Column(db.Text, nullable=True)
    uploaded_file_path = db.Column(db.String(255), nullable=True)
    pdf_path = db.Column(db.String(255), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "consultation_id": self.consultation_id,
            "dentist_id": self.dentist_id,
            "medicines": self.medicines,
            "instructions": self.instructions,
            "uploaded_file_path": self.uploaded_file_path,
            "pdf_path": self.pdf_path,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class Report(TimestampMixin, db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="CASCADE"), nullable=True)
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    report_type = db.Column(db.String(32), nullable=False)


class OCRRecord(TimestampMixin, db.Model):
    __tablename__ = "ocr_records"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="SET NULL"), nullable=True)
    source_type = db.Column(db.String(32), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    extracted_text = db.Column(db.Text, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "source_type": self.source_type,
            "file_path": self.file_path,
            "extracted_text": self.extracted_text,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat(),
        }


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = db.Column(db.String(120), nullable=False)
    resource_type = db.Column(db.String(80), nullable=False)
    resource_id = db.Column(db.String(80), nullable=True)
    ip_address = db.Column(db.String(80), nullable=False)
    user_agent = db.Column(db.String(255), nullable=False)
    details = db.Column(JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "action": self.action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "ip_address": self.ip_address,
            "created_at": self.created_at.isoformat(),
            "details": self.details,
        }
