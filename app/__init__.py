
from flask import Flask
from dotenv import load_dotenv

from app.config import Config
from app.extensions import db, login_manager


def create_app():

    # Memuat environment variable
    load_dotenv()

    # Membuat aplikasi Flask
    app = Flask(__name__)
    app.config.from_object(Config)

    # Inisialisasi database
    db.init_app(app)

    # Inisialisasi Flask-Login
    login_manager.init_app(app)

    # Import model User
    from app.models.user import User

    # Mengambil user berdasarkan ID saat login
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Registrasi model
    from app import models

    # Registrasi blueprint
    from app.routes import public_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)

    # Tes koneksi database
    @app.route("/test-db")
    def test_db():
        from sqlalchemy import text

        try:
            db.session.execute(text("SELECT 1"))
            return "Koneksi database berhasil!"

        except Exception as e:
            return f"Koneksi database gagal: {e}"

    return app
