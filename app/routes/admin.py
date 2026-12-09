from functools import wraps

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app.models.user import User

from app.models.penyakit import Penyakit
from app.models.gejala import Gejala
from app.models.aturan import Aturan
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