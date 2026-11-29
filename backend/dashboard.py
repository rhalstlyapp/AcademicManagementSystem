"""Ringkasan angka utama untuk dashboard SIAKAD.

Dashboard:
- Admin melihat statistik seluruh sistem.
- Dosen melihat statistik berdasarkan program studinya.
- Mahasiswa tidak menggunakan fungsi ini karena dashboard mahasiswa
  memakai backend.ipk dan backend.tugas secara langsung.
"""
from database import connection as db
from utils import session
from utils.permissions import ADMIN, DOSEN, MAHASISWA, require_role
from utils.validators import ValidationError


@require_role(ADMIN, DOSEN, MAHASISWA)
def ringkasan():
    """Mengambil statistik dashboard sesuai role pengguna yang aktif.

    Admin:
        Melihat statistik seluruh sistem.

    Dosen:
        Hanya melihat statistik mahasiswa, dosen, dan program studi
        pada program studi tempat dosen tersebut terdaftar.
    """
    pengguna = session.get_user()

    if pengguna["role"] == DOSEN:
        profil_dosen = db.fetch_one(
            """
            SELECT prodi_id
            FROM dosen
            WHERE user_id = %s
              AND status NOT IN ('Pensiun', 'Keluar')
            """,
            (pengguna["user_id"],),
        )

        if profil_dosen is None:
            raise ValidationError(
                "Profil dosen tidak ditemukan atau tidak aktif."
            )

        prodi_id = profil_dosen["prodi_id"]

        return db.fetch_one(
            """
            SELECT
                (
                    SELECT COUNT(*)
                    FROM mahasiswa
                    WHERE prodi_id = %s
                ) AS jumlah_mahasiswa,

                (
                    SELECT COUNT(*)
                    FROM v_ipk v
                    JOIN mahasiswa m
                        ON m.nim = v.nim
                    WHERE m.prodi_id = %s
                ) AS mahasiswa_dengan_ipk,

                (
                    SELECT COUNT(*)
                    FROM nilai_mahasiswa nm
                    JOIN mahasiswa m
                        ON m.mahasiswa_id = nm.mahasiswa_id
                    WHERE nm.is_final = TRUE
                      AND m.prodi_id = %s
                ) AS jumlah_nilai_final,

                (
                    SELECT ROUND(AVG(v.ipk), 2)
                    FROM v_ipk v
                    JOIN mahasiswa m
                        ON m.nim = v.nim
                    WHERE m.prodi_id = %s
                ) AS ipk_rata_rata,

                (
                    SELECT COUNT(*)
                    FROM dosen
                    WHERE prodi_id = %s
                      AND status = 'Aktif'
                ) AS jumlah_dosen_aktif,

                1 AS jumlah_prodi,

                (
                    SELECT kode_semester
                    FROM semester_akademik
                    WHERE is_aktif = TRUE
                    ORDER BY semester_id DESC
                    LIMIT 1
                ) AS semester_aktif
            """,
            (
                prodi_id,
                prodi_id,
                prodi_id,
                prodi_id,
                prodi_id,
            ),
        )

    # Admin melihat statistik seluruh sistem.
    return db.fetch_one(
        """
        SELECT
            (
                SELECT COUNT(*)
                FROM mahasiswa
            ) AS jumlah_mahasiswa,

            (
                SELECT COUNT(*)
                FROM v_ipk
            ) AS mahasiswa_dengan_ipk,

            (
                SELECT COUNT(*)
                FROM nilai_mahasiswa
                WHERE is_final = TRUE
            ) AS jumlah_nilai_final,

            (
                SELECT ROUND(AVG(ipk), 2)
                FROM v_ipk
            ) AS ipk_rata_rata,

            (
                SELECT COUNT(*)
                FROM dosen
                WHERE status = 'Aktif'
            ) AS jumlah_dosen_aktif,

            (
                SELECT COUNT(*)
                FROM program_studi
            ) AS jumlah_prodi,

            (
                SELECT kode_semester
                FROM semester_akademik
                WHERE is_aktif = TRUE
                ORDER BY semester_id DESC
                LIMIT 1
            ) AS semester_aktif
        """
    )
