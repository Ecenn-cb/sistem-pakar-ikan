from functools import wraps

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app.models.user import User

from app.models.penyakit import Penyakit
from app.models.gejala import Gejala
from app.models.aturan import Aturan
from app.models.riwayat_konsultasi import RiwayatKonsultasi

from app.extensions import db

import json
from app.models.riwayat_konsultasi import RiwayatKonsultasi

admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


def admin_required(func):
    @wraps(func)
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != "admin":
            flash("Kamu tidak memiliki akses admin.", "danger")
            return redirect(url_for("public.index"))

        return func(*args, **kwargs)

    return wrapper


@admin_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password) and user.role == "admin":
            login_user(user)

            flash("Login berhasil. Selamat datang!", "success")

            return redirect(url_for("admin.dashboard"))

        flash("Username atau password salah.", "danger")

    return render_template("admin/login.html")


@admin_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()

    flash("Kamu berhasil logout.", "success")

    return redirect(url_for("admin.login"))


@admin_bp.route("/dashboard")
@admin_required
def dashboard():

    total_penyakit = Penyakit.query.count()
    total_gejala = Gejala.query.count()
    total_aturan = Aturan.query.count()
    total_konsultasi = RiwayatKonsultasi.query.count()

    return render_template(
        "admin/dashboard.html",
        total_penyakit=total_penyakit,
        total_gejala=total_gejala,
        total_aturan=total_aturan,
        total_konsultasi=total_konsultasi
    )

# ==============================
# CRUD DATA PENYAKIT

# Menampilkan seluruh penyakit
@admin_bp.route("/penyakit")
@admin_required
def penyakit_index():

    semua_penyakit = Penyakit.query.order_by(
        Penyakit.kode.asc()
    ).all()

    return render_template(
        "admin/penyakit/index.html",
        penyakit=semua_penyakit
    )

# Menambahkan penyakit

@admin_bp.route("/penyakit/tambah", methods=["GET", "POST"])
@admin_required
def penyakit_tambah():

    if request.method == "POST":

        kode = request.form.get("kode", "").strip().upper()
        nama = request.form.get("nama", "").strip()
        deskripsi = request.form.get("deskripsi", "").strip()
        penanganan = request.form.get("penanganan", "").strip()
        pencegahan = request.form.get("pencegahan", "").strip()

        if not kode or not nama:
            flash("Kode dan nama penyakit wajib diisi.", "warning")
            return render_template("admin/penyakit/form.html", mode="tambah")

        # Memeriksa kode duplikat
        kode_ada = Penyakit.query.filter_by(kode=kode).first()

        if kode_ada:
            flash("Kode penyakit sudah digunakan.", "danger")
            return render_template("admin/penyakit/form.html", mode="tambah")

        penyakit_baru = Penyakit(
            kode=kode,
            nama=nama,
            deskripsi=deskripsi,
            penanganan=penanganan,
            pencegahan=pencegahan
        )

        db.session.add(penyakit_baru)
        db.session.commit()

        flash("Data penyakit berhasil ditambahkan.", "success")
        return redirect(url_for("admin.penyakit_index"))

    return render_template(
        "admin/penyakit/form.html",
        mode="tambah"
    )


# Mengubah penyakit
@admin_bp.route("/penyakit/<int:id>/edit", methods=["GET", "POST"])
@admin_required
def penyakit_edit(id):

    penyakit = db.get_or_404(Penyakit, id)

    if request.method == "POST":

        kode = request.form.get("kode", "").strip().upper()
        nama = request.form.get("nama", "").strip()

        if not kode or not nama:
            flash("Kode dan nama penyakit wajib diisi.", "warning")
            return render_template(
                "admin/penyakit/form.html",
                mode="edit",
                penyakit=penyakit
            )

        # Memeriksa kode duplikat selain data yang sedang diedit
        kode_ada = Penyakit.query.filter(
            Penyakit.kode == kode,
            Penyakit.id != id
        ).first()

        if kode_ada:
            flash("Kode penyakit sudah digunakan.", "danger")
            return render_template(
                "admin/penyakit/form.html",
                mode="edit",
                penyakit=penyakit
            )

        penyakit.kode = kode
        penyakit.nama = nama
        penyakit.deskripsi = request.form.get("deskripsi", "").strip()
        penyakit.penanganan = request.form.get("penanganan", "").strip()
        penyakit.pencegahan = request.form.get("pencegahan", "").strip()

        db.session.commit()

        flash("Data penyakit berhasil diperbarui.", "success")
        return redirect(url_for("admin.penyakit_index"))

    return render_template(
        "admin/penyakit/form.html",
        mode="edit",
        penyakit=penyakit
    )


# Menghapus penyakit
@admin_bp.route("/penyakit/<int:id>/hapus", methods=["POST"])
@admin_required
def penyakit_hapus(id):

    penyakit = db.get_or_404(Penyakit, id)

    db.session.delete(penyakit)
    db.session.commit()

    flash("Data penyakit berhasil dihapus.", "success")

    return redirect(url_for("admin.penyakit_index"))


# ==========================================
# CRUD DATA GEJALA

# Menampilkan seluruh gejala
@admin_bp.route("/gejala")
@admin_required
def gejala_index():

    semua_gejala = Gejala.query.order_by(
        Gejala.kode.asc()
    ).all()

    return render_template(
        "admin/gejala/index.html",
        gejala=semua_gejala
    )


# Menambahkan gejala
@admin_bp.route("/gejala/tambah", methods=["GET", "POST"])
@admin_required
def gejala_tambah():

    if request.method == "POST":

        kode = request.form.get("kode", "").strip().upper()
        nama = request.form.get("nama", "").strip()
        sumber = request.form.get("sumber", "").strip()

        if not kode or not nama:
            flash("Kode dan nama gejala wajib diisi.", "warning")

            return render_template(
                "admin/gejala/form.html",
                mode="tambah"
            )

        # Memeriksa kode duplikat
        kode_ada = Gejala.query.filter_by(kode=kode).first()

        if kode_ada:
            flash("Kode gejala sudah digunakan.", "danger")

            return render_template(
                "admin/gejala/form.html",
                mode="tambah"
            )

        gejala_baru = Gejala(
            kode=kode,
            nama=nama,
            sumber=sumber or None
        )

        db.session.add(gejala_baru)
        db.session.commit()

        flash("Data gejala berhasil ditambahkan.", "success")

        return redirect(url_for("admin.gejala_index"))

    return render_template(
        "admin/gejala/form.html",
        mode="tambah"
    )


# Mengubah gejala
@admin_bp.route("/gejala/<int:id>/edit", methods=["GET", "POST"])
@admin_required
def gejala_edit(id):

    gejala = db.get_or_404(Gejala, id)

    if request.method == "POST":

        kode = request.form.get("kode", "").strip().upper()
        nama = request.form.get("nama", "").strip()
        sumber = request.form.get("sumber", "").strip()

        if not kode or not nama:
            flash("Kode dan nama gejala wajib diisi.", "warning")

            return render_template(
                "admin/gejala/form.html",
                mode="edit",
                gejala=gejala
            )

        # Memeriksa kode duplikat selain data yang sedang diedit
        kode_ada = Gejala.query.filter(
            Gejala.kode == kode,
            Gejala.id != id
        ).first()

        if kode_ada:
            flash("Kode gejala sudah digunakan.", "danger")

            return render_template(
                "admin/gejala/form.html",
                mode="edit",
                gejala=gejala
            )

        gejala.kode = kode
        gejala.nama = nama
        gejala.sumber = sumber or None

        db.session.commit()

        flash("Data gejala berhasil diperbarui.", "success")

        return redirect(url_for("admin.gejala_index"))

    return render_template(
        "admin/gejala/form.html",
        mode="edit",
        gejala=gejala
    )


# Menghapus gejala
@admin_bp.route("/gejala/<int:id>/hapus", methods=["POST"])
@admin_required
def gejala_hapus(id):

    gejala = db.get_or_404(Gejala, id)

    # Periksa apakah gejala memiliki aturan terkait
    jumlah_aturan = len(gejala.aturan)

    db.session.delete(gejala)
    db.session.commit()

    if jumlah_aturan > 0:
        flash(
            f"Gejala berhasil dihapus beserta {jumlah_aturan} aturan terkait.",
            "warning"
        )
    else:
        flash("Data gejala berhasil dihapus.", "success")

    return redirect(url_for("admin.gejala_index"))


# ==========================================
# CRUD BASIS ATURAN

# Menampilkan seluruh aturan
@admin_bp.route("/aturan")
@admin_required
def aturan_index():

    semua_aturan = Aturan.query.order_by(
        Aturan.kode_aturan.asc()
    ).all()

    return render_template(
        "admin/aturan/index.html",
        aturan=semua_aturan
    )


# Menambahkan aturan
@admin_bp.route("/aturan/tambah", methods=["GET", "POST"])
@admin_required
def aturan_tambah():

    daftar_penyakit = Penyakit.query.order_by(Penyakit.kode.asc()).all()
    daftar_gejala = Gejala.query.order_by(Gejala.kode.asc()).all()

    if request.method == "POST":

        kode_aturan = request.form.get(
            "kode_aturan", ""
        ).strip().upper()

        penyakit_id = request.form.get("penyakit_id", type=int)
        gejala_id = request.form.get("gejala_id", type=int)
        cf_pakar = request.form.get("cf_pakar", type=float)

        if not kode_aturan or not penyakit_id or not gejala_id or cf_pakar is None:
            flash("Semua kolom wajib diisi.", "warning")

        elif not 0 <= cf_pakar <= 1:
            flash("Nilai CF pakar harus antara 0 sampai 1.", "warning")

        elif not Penyakit.query.get(penyakit_id) or not Gejala.query.get(gejala_id):
            flash("Penyakit atau gejala yang dipilih tidak ditemukan.", "danger")

        elif Aturan.query.filter_by(kode_aturan=kode_aturan).first():
            flash("Kode aturan sudah digunakan.", "danger")

        elif Aturan.query.filter_by(
            penyakit_id=penyakit_id,
            gejala_id=gejala_id
        ).first():
            flash("Kombinasi penyakit dan gejala tersebut sudah memiliki aturan.", "warning")

        else:
            aturan_baru = Aturan(
                kode_aturan=kode_aturan,
                penyakit_id=penyakit_id,
                gejala_id=gejala_id,
                cf_pakar=cf_pakar
            )

            db.session.add(aturan_baru)
            db.session.commit()

            flash("Aturan berhasil ditambahkan.", "success")
            return redirect(url_for("admin.aturan_index"))

    return render_template(
        "admin/aturan/form.html",
        mode="tambah",
        daftar_penyakit=daftar_penyakit,
        daftar_gejala=daftar_gejala
    )


# Mengedit aturan
@admin_bp.route("/aturan/<int:id>/edit", methods=["GET", "POST"])
@admin_required
def aturan_edit(id):

    aturan = db.get_or_404(Aturan, id)

    daftar_penyakit = Penyakit.query.order_by(Penyakit.kode.asc()).all()
    daftar_gejala = Gejala.query.order_by(Gejala.kode.asc()).all()

    if request.method == "POST":

        kode_aturan = request.form.get(
            "kode_aturan", ""
        ).strip().upper()

        penyakit_id = request.form.get("penyakit_id", type=int)
        gejala_id = request.form.get("gejala_id", type=int)
        cf_pakar = request.form.get("cf_pakar", type=float)

        if not kode_aturan or not penyakit_id or not gejala_id or cf_pakar is None:
            flash("Semua kolom wajib diisi.", "warning")

        elif not 0 <= cf_pakar <= 1:
            flash("Nilai CF pakar harus antara 0 sampai 1.", "warning")

        elif not Penyakit.query.get(penyakit_id) or not Gejala.query.get(gejala_id):
            flash("Penyakit atau gejala yang dipilih tidak ditemukan.", "danger")

        elif Aturan.query.filter(
            Aturan.kode_aturan == kode_aturan,
            Aturan.id != id
        ).first():
            flash("Kode aturan sudah digunakan.", "danger")

        elif Aturan.query.filter(
            Aturan.penyakit_id == penyakit_id,
            Aturan.gejala_id == gejala_id,
            Aturan.id != id
        ).first():
            flash("Kombinasi penyakit dan gejala tersebut sudah memiliki aturan.", "warning")

        else:
            aturan.kode_aturan = kode_aturan
            aturan.penyakit_id = penyakit_id
            aturan.gejala_id = gejala_id
            aturan.cf_pakar = cf_pakar

            db.session.commit()

            flash("Aturan berhasil diperbarui.", "success")
            return redirect(url_for("admin.aturan_index"))

    return render_template(
        "admin/aturan/form.html",
        mode="edit",
        aturan=aturan,
        daftar_penyakit=daftar_penyakit,
        daftar_gejala=daftar_gejala
    )


# Menghapus aturan
@admin_bp.route("/aturan/<int:id>/hapus", methods=["POST"])
@admin_required
def aturan_hapus(id):

    aturan = db.get_or_404(Aturan, id)

    db.session.delete(aturan)
    db.session.commit()

    flash("Aturan berhasil dihapus.", "success")

    return redirect(url_for("admin.aturan_index"))

# ==========================================
# 6.6 MANAJEMEN RIWAYAT KONSULTASI

@admin_bp.route("/riwayat")
@admin_required
def riwayat_index():

    riwayat = RiwayatKonsultasi.query.order_by(
        RiwayatKonsultasi.tanggal.desc()
    ).all()

    return render_template(
        "admin/riwayat/index.html",
        riwayat=riwayat
    )


@admin_bp.route("/riwayat/<int:id>")
@admin_required
def riwayat_detail(id):

    data = RiwayatKonsultasi.query.get_or_404(id)

    # Mengubah JSON menjadi objek Python
    try:
        gejala = json.loads(data.gejala_dipilih)
    except (json.JSONDecodeError, TypeError):
        gejala = data.gejala_dipilih

    try:
        hasil = json.loads(data.hasil_diagnosa)
    except (json.JSONDecodeError, TypeError):
        hasil = data.hasil_diagnosa

    return render_template(
        "admin/riwayat/detail.html",
        data=data,
        gejala=gejala,
        hasil=hasil
    )


# ==========================================
# HAPUS SATU RIWAYAT KONSULTASI
# ==========================================

@admin_bp.route("/riwayat/<int:id>/hapus", methods=["POST"])
@admin_required
def riwayat_hapus(id):

    data = RiwayatKonsultasi.query.get_or_404(id)

    try:
        db.session.delete(data)
        db.session.commit()

        flash("Riwayat konsultasi berhasil dihapus.", "success")

    except Exception as e:
        db.session.rollback()
        flash("Gagal menghapus riwayat konsultasi.", "danger")

    return redirect(url_for("admin.riwayat_index"))


# ==========================================
# HAPUS SELURUH RIWAYAT KONSULTASI

@admin_bp.route("/riwayat/hapus-semua", methods=["POST"])
@admin_required
def riwayat_hapus_semua():

    try:
        total = RiwayatKonsultasi.query.count()

        if total == 0:
            flash("Tidak ada riwayat konsultasi untuk dihapus.", "warning")
        else:
            RiwayatKonsultasi.query.delete(synchronize_session=False)
            db.session.commit()

            flash(
                f"Berhasil menghapus seluruh {total} riwayat konsultasi.",
                "success"
            )

    except Exception as e:
        db.session.rollback()
        flash("Gagal menghapus seluruh riwayat konsultasi.", "danger")

    return redirect(url_for("admin.riwayat_index"))
