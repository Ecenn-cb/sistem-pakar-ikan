
from flask import Blueprint, render_template
from app.models import Penyakit

import json

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from app.extensions import db
from app.models import (
    Penyakit,
    Gejala,
    RiwayatKonsultasi
)

from app.services.certainty_factor import diagnosa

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



# HALAMAN KONSULTASI
@public_bp.route("/konsultasi", methods=["GET", "POST"])
def konsultasi():

    # Mengambil semua gejala dari database
    semua_gejala = Gejala.query.order_by(
        Gejala.kode
    ).all()

    # Jika pengguna mengirim form
    if request.method == "POST":

        input_user = {}
        gejala_dipilih = []

        for gejala in semua_gejala:

            checkbox = request.form.get(
                f"gejala_{gejala.id}"
            )

            # Jika gejala dicentang
            if checkbox == "ya":

                nilai = request.form.get(
                    f"keyakinan_{gejala.id}"
                )

                # Validasi pilihan keyakinan
                if nilai not in ("0.2", "0.8"):
                    flash(
                        f"Pilih tingkat keyakinan untuk {gejala.kode}.",
                        "danger"
                    )
                    return render_template(
                        "konsultasi/index.html",
                        gejala=semua_gejala
                    )

                cf_user = float(nilai)

                input_user[gejala.kode] = cf_user

                gejala_dipilih.append({
                    "kode": gejala.kode,
                    "nama": gejala.nama,
                    "cf_user": cf_user
                })

        # Validasi jika tidak ada gejala
        if not input_user:
            flash(
                "Silakan pilih minimal satu gejala.",
                "warning"
            )
            return render_template(
                "konsultasi/index.html",
                gejala=semua_gejala
            )

        # Menjalankan mesin inferensi CF
        hasil = diagnosa(input_user)

        if not hasil:
            flash(
                "Diagnosis tidak dapat dilakukan.",
                "warning"
            )
            return redirect(url_for("public.konsultasi"))

        # Menyiapkan data hasil untuk disimpan
        hasil_simpan = []

        for item in hasil:

            penyakit = item["penyakit"]

            hasil_simpan.append({
                "kode": penyakit.kode,
                "nama": penyakit.nama,
                "cf": item["cf"],
                "persentase": item["persentase"],
                "tingkat": item["tingkat"],
                "rincian": item["rincian"]
            })

        # Menyimpan riwayat konsultasi
        riwayat = RiwayatKonsultasi(
            gejala_dipilih=json.dumps(
                gejala_dipilih,
                ensure_ascii=False
            ),
            hasil_diagnosa=json.dumps(
                hasil_simpan,
                ensure_ascii=False
            ),
            penyakit_tertinggi=hasil[0]["penyakit"].nama,
            nilai_cf=hasil[0]["cf"]
        )

        db.session.add(riwayat)
        db.session.commit()

        # Menampilkan halaman hasil
        return render_template(
            "konsultasi/hasil.html",
            hasil=hasil,
            gejala_dipilih=gejala_dipilih,
            riwayat=riwayat
        )

    return render_template(
        "konsultasi/index.html",
        gejala=semua_gejala
    )

# routing riwayat
import json

@public_bp.route("/riwayat")
def riwayat():
    semua_riwayat = RiwayatKonsultasi.query.order_by(
        RiwayatKonsultasi.id.desc()
    ).all()

    data_riwayat = []

    for item in semua_riwayat:
        # Mengubah JSON menjadi list Python
        try:
            gejala = json.loads(item.gejala_dipilih or "[]")
        except (json.JSONDecodeError, TypeError):
            gejala = []

        try:
            hasil = json.loads(item.hasil_diagnosa or "[]")
        except (json.JSONDecodeError, TypeError):
            hasil = []

        # Menyiapkan data hasil diagnosis
        for penyakit in hasil:
            cf = float(penyakit.get("cf", 0))
            persentase = float(
                penyakit.get("persentase", cf * 100)
            )

            penyakit["persentase"] = round(persentase, 2)

            penyakit["kategori"] = (
                penyakit.get("tingkat")
                or penyakit.get("tingkat_cf")
                or penyakit.get("kategori")
                or "Belum dikategorikan"
            )

        data_riwayat.append({
            "riwayat": item,
            "gejala": gejala,
            "hasil": hasil
        })

    return render_template(
        "konsultasi/riwayat.html",
        data_riwayat=data_riwayat
    )