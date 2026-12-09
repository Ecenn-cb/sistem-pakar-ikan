
from flask import Blueprint, render_template
from app.models import Penyakit

public_bp = Blueprint("public", __name__)


# Halaman Beranda
@public_bp.route("/")
def index():
    jumlah_penyakit = Penyakit.query.count()

    return render_template(
        "index.html",
        jumlah_penyakit=jumlah_penyakit
    )


# Halaman Daftar Penyakit
@public_bp.route("/penyakit")
def daftar_penyakit():

    penyakit = Penyakit.query.order_by(
        Penyakit.kode
    ).all()

    return render_template(
        "penyakit/index.html",
        penyakit=penyakit
    )
