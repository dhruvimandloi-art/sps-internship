from flask import Flask
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix

from app.config import Config
from app.extensions import bcrypt, db, jwt, migrate
from app.routes.auth import auth_bp
from app.routes.consultations import consultations_bp
from app.routes.dashboard import dashboard_bp
from app.routes.ocr_routes import ocr_bp
from app.routes.patients import patients_bp
from app.routes.prescriptions import prescriptions_bp
from app.routes.reports import reports_bp
from app.routes.search import search_bp
from app.utils.security import ensure_upload_dir


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

    CORS(app, supports_credentials=False, resources={r"/api/*": {"origins": "*"}})

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    bcrypt.init_app(app)

    ensure_upload_dir(app.config["UPLOAD_FOLDER"])
    ensure_upload_dir(f"{app.config['UPLOAD_FOLDER']}/prescriptions")
    ensure_upload_dir(f"{app.config['UPLOAD_FOLDER']}/reports")
    ensure_upload_dir(f"{app.config['UPLOAD_FOLDER']}/ocr")
    ensure_upload_dir(f"{app.config['UPLOAD_FOLDER']}/pdf")

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(patients_bp, url_prefix="/api/patients")
    app.register_blueprint(consultations_bp, url_prefix="/api/consultations")
    app.register_blueprint(prescriptions_bp, url_prefix="/api/prescriptions")
    app.register_blueprint(reports_bp, url_prefix="/api/reports")
    app.register_blueprint(ocr_bp, url_prefix="/api/ocr")
    app.register_blueprint(search_bp, url_prefix="/api/search")

    @app.get("/api/health")
    def health():
        return {"status": "ok", "service": "secure-dental-api"}

    return app
