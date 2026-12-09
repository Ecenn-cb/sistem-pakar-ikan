import os
from flask import Flask, render_template
from dotenv import load_dotenv

from app.config import Config
from app.extensions import db

# import model

from app.models.penyakit import Penyakit
from app.models.gejala import Gejala
from app.models.aturan import Aturan
from app.models.riwayat_konsultasi import RiwayatKonsultasi


def create_app():

    # Membaca konfigurasi .env
    load_dotenv()

    # Membuat aplikasi Flask
    app = Flask(__name__)

    # Menggunakan konfigurasi
    app.config.from_object(Config)

    # Menghubungkan SQLAlchemy
    db.init_app(app)

    # mendaftarkan seluruh model
    from app import models

    # Halaman beranda
    @app.route("/")
    def index():
        return render_template("index.html")

    # test DB
    # @app.route("/test-db")
    # def test_db():
    #     from sqlalchemy import text

    #     try:
    #         db.session.execute(text("SELECT 1"))
    #         return "Koneksi database berhasil!"
    #     except Exception as e:
    #         return f"Koneksi database gagal: {e}"

    return app