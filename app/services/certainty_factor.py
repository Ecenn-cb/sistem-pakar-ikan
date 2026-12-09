
from app.models import Penyakit


def cf_gabung(cf1, cf2):
    """
    Menggabungkan dua nilai CF berdasarkan rumus MYCIN.
    """

    # Jika keduanya positif
    if cf1 >= 0 and cf2 >= 0:
        return cf1 + cf2 * (1 - cf1)

    # Jika keduanya negatif
    if cf1 < 0 and cf2 < 0:
        return cf1 + cf2 * (1 + cf1)

    # Jika berbeda tanda
    penyebut = 1 - min(abs(cf1), abs(cf2))

    if penyebut == 0:
        return 0.0

    return (cf1 + cf2) / penyebut


def tingkat_cf(cf):
    """
    Mengubah nilai CF menjadi kategori.
    Mengikuti kategori pada program simulasi dokumen.
    """

    if cf >= 0.8:
        return "Sangat kuat"

    if cf >= 0.6:
        return "Kuat"

    if cf >= 0.4:
        return "Sedang"

    return "Lemah"


def diagnosa(input_user):
    """
    input_user:
    {
        "G01": 0.8,
        "G02": 0.8,
        "G03": 0.8,
        "G04": 0.2
    }

    Menghasilkan hasil diagnosis setiap penyakit.
    """

    hasil = []

    # Mengambil seluruh penyakit
    semua_penyakit = Penyakit.query.order_by(
        Penyakit.kode
    ).all()

    for penyakit in semua_penyakit:

        cf_total = None
        rincian = []

        # Mengurutkan aturan berdasarkan kode
        aturan_aktif = sorted(
            penyakit.aturan,
            key=lambda x: x.kode_aturan
        )

        for aturan in aturan_aktif:

            # Mengambil nilai CF pengguna
            cf_user = input_user.get(
                aturan.gejala.kode, 0
            )

            # Gejala yang tidak dipilih tidak dihitung
            if cf_user <= 0:
                continue

            # Menghitung CF setiap aturan
            cf_rule = cf_user * aturan.cf_pakar

            # Menggabungkan CF
            if cf_total is None:
                cf_total = cf_rule
            else:
                cf_total = cf_gabung(
                    cf_total,
                    cf_rule
                )

            # Menyimpan detail perhitungan
            rincian.append({
                "kode_aturan": aturan.kode_aturan,
                "kode_gejala": aturan.gejala.kode,
                "nama_gejala": aturan.gejala.nama,
                "cf_user": cf_user,
                "cf_pakar": aturan.cf_pakar,
                "cf_rule": cf_rule,
                "cf_gabungan": cf_total
            })

        # Hanya penyakit dengan aturan aktif yang dimasukkan
        if cf_total is not None:

            hasil.append({
                "penyakit": penyakit,
                "cf": cf_total,
                "persentase": cf_total * 100,
                "tingkat": tingkat_cf(cf_total),
                "rincian": rincian
            })

    # Mengurutkan berdasarkan CF tertinggi
    hasil.sort(
        key=lambda x: x["cf"],
        reverse=True
    )

    return hasil
