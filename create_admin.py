from getpass import getpass

from app import create_app
from app.extensions import db
from app.models.user import User

# Import model lainnya agar metadata tabel ikut terdaftar.
# Sesuaikan dengan nama file model yang ada di proyekmu.
from app.models.penyakit import Penyakit
from app.models.gejala import Gejala
from app.models.aturan import Aturan
from app.models.riwayat_konsultasi import RiwayatKonsultasi


app = create_app()

with app.app_context():

    db.create_all()

    username = input("Username admin: ").strip()
    password = getpass("Password admin: ")
    konfirmasi = getpass("Konfirmasi password: ")

    if not username or not password:
        print("Username dan password tidak boleh kosong.")

    elif password != konfirmasi:
        print("Konfirmasi password tidak sesuai.")

    elif User.query.filter_by(username=username).first():
        print("Username sudah digunakan.")

    else:
        admin = User(
            username=username,
            role="admin"
        )

        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        print("Akun admin berhasil dibuat.")