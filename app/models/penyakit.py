
from app.extensions import db


class Penyakit(db.Model):

    __tablename__ = "penyakit"

    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(10), unique=True, nullable=False)
    nama = db.Column(db.String(150), nullable=False)

    deskripsi = db.Column(db.Text, nullable=True)
    penanganan = db.Column(db.Text, nullable=True)
    pencegahan = db.Column(db.Text, nullable=True)

    # Relasi ke tabel aturan
    aturan = db.relationship(
        "Aturan",
        back_populates="penyakit",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Penyakit {self.nama}>"
