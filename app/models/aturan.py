
from app.extensions import db


class Aturan(db.Model):

    __tablename__ = "aturan"

    id = db.Column(db.Integer, primary_key=True)

    kode_aturan = db.Column(
        db.String(10),
        unique=True,
        nullable=False
    )

    penyakit_id = db.Column(
        db.Integer,
        db.ForeignKey("penyakit.id"),
        nullable=False
    )

    gejala_id = db.Column(
        db.Integer,
        db.ForeignKey("gejala.id"),
        nullable=False
    )

    cf_pakar = db.Column(db.Float, nullable=False)

    # Relasi ke tabel penyakit
    penyakit = db.relationship(
        "Penyakit",
        back_populates="aturan"
    )

    # Relasi ke tabel gejala
    gejala = db.relationship(
        "Gejala",
        back_populates="aturan"
    )

    def __repr__(self):
        return f"<Aturan {self.kode_aturan}>"
