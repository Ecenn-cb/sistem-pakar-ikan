
from flask import Flask
from dotenv import load_dotenv

from app.config import Config
from app.extensions import db


def create_app():

    load_dotenv()

    app = Flask(__name__)
    app.config.from_object(Config)

    # Inisialisasi database
    db.init_app(app)

    # Registrasi model
    from app import models

    # Registrasi routing
    from app.routes import public_bp
    app.register_blueprint(public_bp)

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
