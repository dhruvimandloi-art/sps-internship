import base64
import os

from dotenv import load_dotenv

from app import create_app
from app.extensions import bcrypt, db
from app.models import Consultation, OCRRecord, Patient, Prescription, User


load_dotenv()
app = create_app()


def ensure_aes_key():
    if not os.getenv("AES_KEY"):
        print("No AES_KEY set. Suggested key:")
        print(base64.urlsafe_b64encode(os.urandom(32)).decode("utf-8"))


def run_seed():
    ensure_aes_key()
    with app.app_context():
        db.create_all()

        if not User.query.filter_by(email="admin@dental.local").first():
            admin = User(
                full_name="System Admin",
                email="admin@dental.local",
                role="admin",
                password_hash=bcrypt.generate_password_hash("Admin@123").decode("utf-8"),
            )
            dentist = User(
                full_name="Dr. Riya Sharma",
                email="dentist@dental.local",
                role="dentist",
                password_hash=bcrypt.generate_password_hash("Dentist@123").decode("utf-8"),
            )
            recep = User(
                full_name="Aarav Desk",
                email="reception@dental.local",
                role="receptionist",
                password_hash=bcrypt.generate_password_hash("Reception@123").decode("utf-8"),
            )
            db.session.add_all([admin, dentist, recep])
            db.session.commit()

        admin_user = User.query.filter_by(email="admin@dental.local").first()
        dentist_user = User.query.filter_by(email="dentist@dental.local").first()

        if Patient.query.count() == 0:
            p1 = Patient(patient_code="PAT-1001", name="Ananya Singh", age=29, gender="Female", created_by=admin_user.id)
            p1.set_sensitive_fields(
                {
                    "phone_number": "+91-9000000001",
                    "email": "ananya@example.com",
                    "address": "Pune, Maharashtra",
                    "medical_history": "No diabetes, mild allergy to penicillin",
                    "dental_history": "Previous root canal in 2023",
                }
            )
            p2 = Patient(patient_code="PAT-1002", name="Rahul Verma", age=41, gender="Male", created_by=admin_user.id)
            p2.set_sensitive_fields(
                {
                    "phone_number": "+91-9000000002",
                    "email": "rahul@example.com",
                    "address": "Bengaluru, Karnataka",
                    "medical_history": "Hypertension",
                    "dental_history": "Sensitive gums",
                }
            )
            db.session.add_all([p1, p2])
            db.session.commit()

        patient = Patient.query.first()
        if Consultation.query.count() == 0 and patient:
            c = Consultation(
                patient_id=patient.id,
                dentist_id=dentist_user.id,
                symptoms="Tooth ache and swelling",
                diagnosis="Acute pulpitis",
                treatment_plan="Root canal procedure with antibiotics",
                notes="Monitor pain response",
            )
            db.session.add(c)
            db.session.commit()

        if Prescription.query.count() == 0 and patient:
            pres = Prescription(
                patient_id=patient.id,
                dentist_id=dentist_user.id,
                medicines=[{"name": "Amoxicillin", "dosage": "500mg", "duration": "5 days"}],
                instructions="After food, twice daily",
            )
            db.session.add(pres)
            db.session.commit()

        if OCRRecord.query.count() == 0 and patient:
            ocr = OCRRecord(
                patient_id=patient.id,
                source_type="prescription",
                file_path="uploads/ocr/sample_prescription.png",
                extracted_text="Take Amoxicillin 500mg twice daily for five days.",
                created_by=admin_user.id,
            )
            db.session.add(ocr)
            db.session.commit()

        print("Seed complete.")


if __name__ == "__main__":
    run_seed()
