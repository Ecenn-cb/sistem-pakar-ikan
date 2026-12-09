
from app.extensions import db
from datetime import datetime


class RiwayatKonsultasi(db.Model):

    __tablename__ = "riwayat_konsultasi"

    id = db.Column(db.Integer, primary_key=True)

    tanggal = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    gejala_dipilih = db.Column(db.Text, nullable=False)

    hasil_diagnosa = db.Column(db.Text, nullable=False)

    penyakit_tertinggi = db.Column(
        db.String(150),
        nullable=True
    )

    nilai_cf = db.Column(
        db.Float,
        nullable=True
    )
