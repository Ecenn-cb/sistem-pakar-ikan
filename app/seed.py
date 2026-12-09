
from app import create_app
from app.extensions import db
from app.models import Penyakit, Gejala, Aturan


app = create_app()


def seed_database():

    with app.app_context():

        # =====================================
        # 1. MEMBUAT TABEL
        # =====================================

        db.create_all()

        # =====================================
        # 2. DATA PENYAKIT
        # =====================================

        data_penyakit = [
            {
                "kode": "P01",
                "nama": "Skabies / Penyakit Kulit",
                "deskripsi": (
                    "Penyakit kulit yang ditandai bercak pada "
                    "kulit dan ikan sering menggosokkan badan."
                ),
                "penanganan": (
                    "Kurangi pemberian pakan dan pisahkan ikan "
                    "yang sakit. Beri vitamin yang dicampur "
                    "ke pakan dengan porsi dikurangi. "
                    "Jaga ikan tetap tenang."
                ),
                "pencegahan": (
                    "Jaga kualitas air, jangan beri pakan "
                    "berlebih atau pakan busuk, dan jangan "
                    "terlalu padat tebar."
                )
            },
            {
                "kode": "P02",
                "nama": "Bintik Putih (White Spot)",
                "deskripsi": (
                    "Ditandai bintik putih kecil di tubuh dan "
                    "sirip. Menurut literatur, penyebabnya "
                    "adalah parasit Ichthyophthirius multifiliis."
                ),
                "penanganan": (
                    "Karantina ikan yang terinfeksi, perbaiki "
                    "kualitas air, kurangi pakan, dan "
                    "konsultasikan pengobatan parasit "
                    "kepada penyuluh perikanan."
                ),
                "pencegahan": (
                    "Jaga kualitas air dan kepadatan tebar, "
                    "serta pisahkan ikan sakit agar tidak menular."
                )
            },
            {
                "kode": "P03",
                "nama": "Keracunan Kualitas Air / Umbalan",
                "deskripsi": (
                    "Terjadi saat air dasar yang kurang oksigen "
                    "dan beracun naik ke permukaan. Ditandai "
                    "ikan megap-megap, lemas, lalu mati "
                    "mendadak dalam jumlah banyak."
                ),
                "penanganan": (
                    "Puasakan ikan atau kurangi pakan agar "
                    "oksigen terjaga, jaga ikan tetap tenang, "
                    "dan pindahkan KJA bila perlu."
                ),
                "pencegahan": (
                    "Pantau cuaca dan tanda umbalan, jangan "
                    "beri pakan berlebih atau pakan busuk."
                )
            }
        ]

        for data in data_penyakit:
            if not Penyakit.query.filter_by(
                kode=data["kode"]
            ).first():
                db.session.add(Penyakit(**data))

        db.session.commit()

        # =====================================
        # 3. DATA GEJALA
        # =====================================

        data_gejala = [
            ("G01", "Ikan kurang bergairah / lesu", "W-5, W-7, W-8"),
            ("G02", "Bercak atau koreng pada kulit", "W-7, W-10"),
            ("G03", "Ikan sering menggosokkan badan", "W-7, W-8, W-10"),
            ("G04", "Bintik putih kecil di tubuh dan sirip", "W-10"),
            ("G05", "Ikan megap-megap di permukaan", "W-7, W-8, W-10"),
            ("G06", "Ikan mati mendadak dalam jumlah banyak", "W-10")
        ]

        for kode, nama, sumber in data_gejala:

            if not Gejala.query.filter_by(kode=kode).first():

                db.session.add(
                    Gejala(
                        kode=kode,
                        nama=nama,
                        sumber=sumber
                    )
                )

        db.session.commit()

        # =====================================
        # 4. DATA ATURAN DAN CF PAKAR
        # =====================================

        data_aturan = [
            ("R01", "P01", "G01", 0.2),
            ("R02", "P01", "G02", 0.8),
            ("R03", "P01", "G03", 0.8),

            ("R04", "P02", "G01", 0.2),
            ("R05", "P02", "G04", 0.8),

            ("R06", "P03", "G01", 0.2),
            ("R07", "P03", "G05", 0.8),
            ("R08", "P03", "G06", 0.8)
        ]

        for kode, kode_p, kode_g, cf in data_aturan:

            if not Aturan.query.filter_by(
                kode_aturan=kode
            ).first():

                penyakit = Penyakit.query.filter_by(
                    kode=kode_p
                ).first()

                gejala = Gejala.query.filter_by(
                    kode=kode_g
                ).first()

                db.session.add(
                    Aturan(
                        kode_aturan=kode,
                        penyakit_id=penyakit.id,
                        gejala_id=gejala.id,
                        cf_pakar=cf
                    )
                )

        db.session.commit()

        print("================================")
        print("SEEDER BERHASIL DIJALANKAN")
        print("================================")
        print("Jumlah penyakit:", Penyakit.query.count())
        print("Jumlah gejala:", Gejala.query.count())
        print("Jumlah aturan:", Aturan.query.count())


if __name__ == "__main__":
    seed_database()
