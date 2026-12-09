from functools import wraps

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app.models.user import User

from app.models.penyakit import Penyakit
from app.models.gejala import Gejala
from app.models.aturan import Aturan
from app.models.riwayat_konsultasi import RiwayatKonsultasi

from app.extensions import db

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
