
from app.extensions import db


class Gejala(db.Model):

    __tablename__ = "gejala"

    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(10), unique=True, nullable=False)
    nama = db.Column(db.String(200), nullable=False)
    sumber = db.Column(db.String(100), nullable=True)

    # Relasi ke tabel aturan
    aturan = db.relationship(
        "Aturan",
        back_populates="gejala",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Gejala {self.nama}>"
