"""Fitur profil pengguna SIAKAD."""

from datetime import datetime
from pathlib import Path

from database import connection as db
from utils import session
from utils.permissions import ADMIN, DOSEN, MAHASISWA
from utils.security import hash_password, verify_password
from utils.validators import (
    AksesDitolak,
    ValidationError,
    cek_nama_orang,
    cek_nim,
    cek_password,
    cek_teks,
    cek_wajib,
)


# ============================================================
# KONFIGURASI FOTO PROFIL
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

FOLDER_FOTO_PROFIL = (
    BASE_DIR / "uploads" / "profile"
)

EKSTENSI_FOTO_DIIJINKAN = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}


# ============================================================
# BANTUAN INTERNAL
# ============================================================

def _pengguna_login():
    """Mengambil data pengguna yang sedang login."""

    pengguna = session.get_user()

    if not pengguna:
        raise AksesDitolak("Anda belum login.")

    return pengguna


def _cek_role(*roles):
    """Memastikan pengguna mempunyai role yang diizinkan."""

    pengguna = _pengguna_login()

    if pengguna.get("role") not in roles:
        raise AksesDitolak(
            "Anda tidak memiliki akses untuk fitur ini."
        )

    return pengguna


# ============================================================
# PROFIL MAHASISWA
# ============================================================

def profil_mahasiswa():
    """Mengambil profil mahasiswa yang sedang login."""

    pengguna = _cek_role(MAHASISWA)

    mahasiswa_id = pengguna.get("mahasiswa_id")

    if not mahasiswa_id:
        raise ValidationError(
            "Profil mahasiswa tidak ditemukan."
        )

    data = db.fetch_one(
        """
        SELECT
            m.mahasiswa_id,
            m.user_id,
            u.foto_profil,

            m.nim,
            m.nama_lengkap,
            m.jenis_kelamin,
            m.tempat_lahir,
            m.tanggal_lahir,
            m.agama,
            m.nik,
            m.alamat,
            m.no_hp,
            m.nama_ayah,
            m.nama_ibu,
            m.angkatan,
            m.status_mahasiswa,

            p.kode_prodi,
            p.nama_prodi,
            p.jenjang,

            d.nama_lengkap AS nama_dosen_pa

        FROM mahasiswa m

        JOIN users u
            ON u.user_id = m.user_id

        JOIN program_studi p
            ON p.prodi_id = m.prodi_id

        LEFT JOIN dosen d
            ON d.dosen_id = m.dosen_pa_id

        WHERE m.mahasiswa_id = %s
        """,
        (mahasiswa_id,),
    )

    if data is None:
        raise ValidationError(
            "Data mahasiswa tidak ditemukan."
        )

    return data


# ============================================================
# PROFIL DOSEN
# ============================================================

def profil_dosen():
    """Mengambil profil dosen yang sedang login."""

    pengguna = _cek_role(DOSEN)

    user_id = pengguna.get("user_id")

    data = db.fetch_one(
        """
        SELECT
            d.dosen_id,
            d.user_id,

            d.nidn,
            d.nip,
            d.nama_lengkap,
            d.jenis_kelamin,
            d.status,

            u.username,
            u.email,
            u.foto_profil,

            p.kode_prodi,
            p.nama_prodi,
            p.jenjang

        FROM dosen d

        JOIN users u
            ON u.user_id = d.user_id

        JOIN program_studi p
            ON p.prodi_id = d.prodi_id

        WHERE d.user_id = %s
        """,
        (user_id,),
    )

    if data is None:
        raise ValidationError(
            "Profil dosen tidak ditemukan."
        )

    return data


# ============================================================
# PROFIL ADMIN
# ============================================================

def profil_admin():
    """Mengambil profil admin yang sedang login."""

    pengguna = _cek_role(ADMIN)

    user_id = pengguna.get("user_id")

    data = db.fetch_one(
        """
        SELECT
            a.admin_id,
            a.user_id,
            a.nama_lengkap,

            u.username,
            u.email,
            u.foto_profil,
            u.is_active,
            u.created_at,
            u.last_login_at

        FROM admin a

        JOIN users u
            ON u.user_id = a.user_id

        WHERE a.user_id = %s
        """,
        (user_id,),
    )

    # Jika admin belum mempunyai baris
    # pada tabel admin, tetap ambil data
    # dari users.
    if data is None:
        data = db.fetch_one(
            """
            SELECT
                u.user_id,
                u.username,
                u.email,
                u.foto_profil,
                u.is_active,
                u.created_at,
                u.last_login_at

            FROM users u

            JOIN roles r
                ON r.role_id = u.role_id

            WHERE u.user_id = %s
              AND r.nama_role = 'admin'
            """,
            (user_id,),
        )

    if data is None:
        raise ValidationError(
            "Profil admin tidak ditemukan."
        )

    return data


# ============================================================
# PROFIL SESUAI ROLE
# ============================================================

def profil_saya():
    """Mengambil profil berdasarkan role pengguna."""

    pengguna = _pengguna_login()

    role = pengguna.get("role")

    if role == MAHASISWA:
        return profil_mahasiswa()

    if role == DOSEN:
        return profil_dosen()

    if role == ADMIN:
        return profil_admin()

    raise AksesDitolak(
        "Role pengguna tidak dikenal."
    )


# ============================================================
# GANTI PASSWORD
# ============================================================

def ganti_password(
    password_lama,
    password_baru,
    konfirmasi_password,
):
    """Mengganti password admin atau dosen."""

    pengguna = _cek_role(
        ADMIN,
        DOSEN,
    )

    password_lama = cek_wajib(
        password_lama,
        "Password lama",
    )

    password_baru = cek_password(
        password_baru,
    )

    if password_baru != konfirmasi_password:
        raise ValidationError(
            "Konfirmasi password baru tidak sama."
        )

    user_id = pengguna.get("user_id")

    data = db.fetch_one(
        """
        SELECT password_hash
        FROM users
        WHERE user_id = %s
        """,
        (user_id,),
    )

    if data is None:
        raise ValidationError(
            "Akun pengguna tidak ditemukan."
        )

    password_hash_lama = data["password_hash"]

    if not password_hash_lama:
        raise ValidationError(
            "Akun ini belum memiliki password."
        )

    if not verify_password(
        password_lama,
        password_hash_lama,
    ):
        raise ValidationError(
            "Password lama salah."
        )

    password_hash_baru = hash_password(
        password_baru,
    )

    db.execute(
        """
        UPDATE users
        SET password_hash = %s
        WHERE user_id = %s
        """,
        (
            password_hash_baru,
            user_id,
        ),
    )

    return True


# ============================================================
# PROFIL MAHASISWA
# EDIT DATA PRIBADI
# ============================================================

def ubah_profil_mahasiswa(
    nama_lengkap,
    jenis_kelamin,
    tempat_lahir,
    tanggal_lahir,
    agama,
    nik,
    alamat,
    no_hp,
    nama_ayah,
    nama_ibu,
):
    """Mengubah data pribadi mahasiswa yang sedang login."""

    pengguna = _cek_role(MAHASISWA)

    mahasiswa_id = pengguna.get("mahasiswa_id")
    if not mahasiswa_id:
        raise ValidationError(
            "Profil mahasiswa tidak ditemukan."
        )

    nama_lengkap = cek_nama_orang(nama_lengkap)

    def opsional_teks(nilai, nama_field, maksimum):
        nilai = "" if nilai is None else str(nilai).strip()
        if not nilai:
            return None
        if len(nilai) > maksimum:
            raise ValidationError(
                f"{nama_field} maksimal {maksimum} karakter."
            )
        return nilai

    jenis_kelamin = (
        None
        if not jenis_kelamin
        else str(jenis_kelamin).strip().upper()
    )

    if jenis_kelamin not in (None, "L", "P"):
        raise ValidationError(
            "Jenis kelamin harus L atau P."
        )

    tempat_lahir = opsional_teks(
        tempat_lahir,
        "Tempat lahir",
        50,
    )

    tanggal_lahir = (
        None
        if not tanggal_lahir
        else str(tanggal_lahir).strip()
    )

    if tanggal_lahir:
        try:
            tanggal_lahir = datetime.strptime(
                tanggal_lahir,
                "%Y-%m-%d",
            ).date()
        except ValueError as exc:
            raise ValidationError(
                "Tanggal lahir harus menggunakan format YYYY-MM-DD."
            ) from exc

    agama = opsional_teks(
        agama,
        "Agama",
        20,
    )

    nik = opsional_teks(
        nik,
        "NIK",
        16,
    )

    if nik and (
        len(nik) != 16
        or not nik.isdigit()
    ):
        raise ValidationError(
            "NIK harus terdiri dari 16 digit angka."
        )

    alamat = opsional_teks(
        alamat,
        "Alamat",
        65535,
    )

    no_hp = opsional_teks(
        no_hp,
        "No. HP",
        20,
    )

    nama_ayah = opsional_teks(
        nama_ayah,
        "Nama ayah",
        100,
    )

    nama_ibu = opsional_teks(
        nama_ibu,
        "Nama ibu",
        100,
    )

    if nik:
        nik_lain = db.fetch_one(
            """
            SELECT mahasiswa_id
            FROM mahasiswa
            WHERE nik = %s
              AND mahasiswa_id <> %s
            """,
            (
                nik,
                mahasiswa_id,
            ),
        )

        if nik_lain:
            raise ValidationError(
                "NIK tersebut sudah digunakan mahasiswa lain."
            )

    db.execute(
        """
        UPDATE mahasiswa
        SET
            nama_lengkap = %s,
            jenis_kelamin = %s,
            tempat_lahir = %s,
            tanggal_lahir = %s,
            agama = %s,
            nik = %s,
            alamat = %s,
            no_hp = %s,
            nama_ayah = %s,
            nama_ibu = %s
        WHERE mahasiswa_id = %s
        """,
        (
            nama_lengkap,
            jenis_kelamin,
            tempat_lahir,
            tanggal_lahir,
            agama,
            nik,
            alamat,
            no_hp,
            nama_ayah,
            nama_ibu,
            mahasiswa_id,
        ),
    )

    return True


# ============================================================
# MAHASISWA
# PENGAJUAN PERUBAHAN NIM
# ============================================================


def ajukan_perubahan_nim(
    nim_baru,
    alasan,
):
    """Membuat pengajuan perubahan NIM."""

    pengguna = _cek_role(MAHASISWA)

    mahasiswa_id = pengguna.get(
        "mahasiswa_id"
    )

    nim_baru = cek_nim(nim_baru)

    alasan = cek_teks(
        alasan,
        "Alasan",
        255,
    )

    mahasiswa = db.fetch_one(
        """
        SELECT nim
        FROM mahasiswa
        WHERE mahasiswa_id = %s
        """,
        (mahasiswa_id,),
    )

    if mahasiswa is None:
        raise ValidationError(
            "Profil mahasiswa tidak ditemukan."
        )

    nim_lama = mahasiswa["nim"]

    if nim_baru == nim_lama:
        raise ValidationError(
            "NIM baru sama dengan NIM saat ini."
        )

    # Pastikan NIM belum digunakan mahasiswa lain.
    if db.fetch_one(
        """
        SELECT mahasiswa_id
        FROM mahasiswa
        WHERE nim = %s
        """,
        (nim_baru,),
    ):
        raise ValidationError(
            "NIM baru sudah digunakan oleh mahasiswa lain."
        )

    # Pastikan username juga belum digunakan.
    if db.fetch_one(
        """
        SELECT user_id
        FROM users
        WHERE username = %s
        """,
        (nim_baru,),
    ):
        raise ValidationError(
            "NIM baru sudah digunakan sebagai username akun."
        )

    # Satu mahasiswa hanya boleh memiliki
    # satu pengajuan yang sedang menunggu.
    pengajuan_aktif = db.fetch_one(
        """
        SELECT pengajuan_id
        FROM pengajuan_perubahan_nim
        WHERE mahasiswa_id = %s
          AND status = 'Menunggu'
        """,
        (mahasiswa_id,),
    )

    if pengajuan_aktif:
        raise ValidationError(
            "Masih ada pengajuan perubahan NIM "
            "yang menunggu diproses admin."
        )

    pengajuan_id = db.execute(
        """
        INSERT INTO pengajuan_perubahan_nim (
            mahasiswa_id,
            nim_lama,
            nim_baru,
            alasan
        )
        VALUES (%s, %s, %s, %s)
        """,
        (
            mahasiswa_id,
            nim_lama,
            nim_baru,
            alasan,
        ),
    )

    return pengajuan_id


# ============================================================
# RIWAYAT PENGAJUAN NIM MAHASISWA
# ============================================================

def riwayat_pengajuan_nim():
    """Mengambil riwayat pengajuan NIM mahasiswa."""

    pengguna = _cek_role(MAHASISWA)

    return db.fetch_all(
        """
        SELECT
            pengajuan_id,
            nim_lama,
            nim_baru,
            alasan,
            status,
            catatan_admin,
            tanggal_pengajuan,
            tanggal_diproses

        FROM pengajuan_perubahan_nim

        WHERE mahasiswa_id = %s

        ORDER BY pengajuan_id DESC
        """,
        (
            pengguna.get("mahasiswa_id"),
        ),
    )


# ============================================================
# ADMIN
# DAFTAR PENGAJUAN NIM
# ============================================================

def daftar_pengajuan_nim():
    """Mengambil seluruh pengajuan perubahan NIM."""

    _cek_role(ADMIN)

    return db.fetch_all(
        """
        SELECT
            p.pengajuan_id,
            p.mahasiswa_id,
            p.nim_lama,
            p.nim_baru,
            p.alasan,
            p.status,
            p.catatan_admin,
            p.tanggal_pengajuan,
            p.tanggal_diproses,

            m.nama_lengkap,

            u.username AS username_mahasiswa

        FROM pengajuan_perubahan_nim p

        JOIN mahasiswa m
            ON m.mahasiswa_id = p.mahasiswa_id

        JOIN users u
            ON u.user_id = m.user_id

        ORDER BY
            CASE
                WHEN p.status = 'Menunggu' THEN 0
                ELSE 1
            END,
            p.pengajuan_id DESC
        """
    )


# ============================================================
# ADMIN
# SETUJUI PENGAJUAN NIM
# ============================================================

def setujui_pengajuan_nim(
    pengajuan_id,
    catatan_admin=None,
):
    """Menyetujui pengajuan perubahan NIM."""

    pengguna = _cek_role(ADMIN)

    pengajuan = db.fetch_one(
        """
        SELECT
            p.pengajuan_id,
            p.mahasiswa_id,
            p.nim_lama,
            p.nim_baru,
            p.status,

            m.user_id

        FROM pengajuan_perubahan_nim p

        JOIN mahasiswa m
            ON m.mahasiswa_id = p.mahasiswa_id

        WHERE p.pengajuan_id = %s
        """,
        (pengajuan_id,),
    )

    if pengajuan is None:
        raise ValidationError(
            "Pengajuan tidak ditemukan."
        )

    if pengajuan["status"] != "Menunggu":
        raise ValidationError(
            "Pengajuan ini sudah diproses."
        )

    nim_baru = pengajuan["nim_baru"]

    # Cek ulang NIM karena data database
    # bisa berubah setelah pengajuan dibuat.
    mahasiswa_lain = db.fetch_one(
        """
        SELECT mahasiswa_id
        FROM mahasiswa
        WHERE nim = %s
          AND mahasiswa_id <> %s
        """,
        (
            nim_baru,
            pengajuan["mahasiswa_id"],
        ),
    )

    if mahasiswa_lain:
        raise ValidationError(
            "NIM baru sudah digunakan mahasiswa lain."
        )

    user_lain = db.fetch_one(
        """
        SELECT user_id
        FROM users
        WHERE username = %s
          AND user_id <> %s
        """,
        (
            nim_baru,
            pengajuan["user_id"],
        ),
    )

    if user_lain:
        raise ValidationError(
            "NIM baru sudah digunakan sebagai username akun lain."
        )

    catatan_admin = (
        None
        if catatan_admin is None
        else str(catatan_admin).strip() or None
    )

    with db.db_cursor(commit=True) as cur:

        # Update username akun mahasiswa.
        cur.execute(
            """
            UPDATE users
            SET username = %s
            WHERE user_id = %s
            """,
            (
                nim_baru,
                pengajuan["user_id"],
            ),
        )

        # Update NIM mahasiswa.
        cur.execute(
            """
            UPDATE mahasiswa
            SET nim = %s
            WHERE mahasiswa_id = %s
            """,
            (
                nim_baru,
                pengajuan["mahasiswa_id"],
            ),
        )

        # Tandai pengajuan sudah diproses.
        cur.execute(
            """
            UPDATE pengajuan_perubahan_nim
            SET
                status = 'Disetujui',
                diproses_oleh = %s,
                catatan_admin = %s,
                tanggal_diproses = %s
            WHERE pengajuan_id = %s
            """,
            (
                pengguna.get("user_id"),
                catatan_admin,
                datetime.now(),
                pengajuan_id,
            ),
        )

    return True


# ============================================================
# ADMIN
# TOLAK PENGAJUAN NIM
# ============================================================

def tolak_pengajuan_nim(
    pengajuan_id,
    catatan_admin,
):
    """Menolak pengajuan perubahan NIM."""

    pengguna = _cek_role(ADMIN)

    catatan_admin = cek_teks(
        catatan_admin,
        "Catatan admin",
        255,
    )

    pengajuan = db.fetch_one(
        """
        SELECT status
        FROM pengajuan_perubahan_nim
        WHERE pengajuan_id = %s
        """,
        (pengajuan_id,),
    )

    if pengajuan is None:
        raise ValidationError(
            "Pengajuan tidak ditemukan."
        )

    if pengajuan["status"] != "Menunggu":
        raise ValidationError(
            "Pengajuan ini sudah diproses."
        )

    db.execute(
        """
        UPDATE pengajuan_perubahan_nim
        SET
            status = 'Ditolak',
            diproses_oleh = %s,
            catatan_admin = %s,
            tanggal_diproses = %s
        WHERE pengajuan_id = %s
        """,
        (
            pengguna.get("user_id"),
            catatan_admin,
            datetime.now(),
            pengajuan_id,
        ),
    )

    return True


# ============================================================
# FOTO PROFIL
# ============================================================

def _siapkan_folder_foto():
    """Membuat folder foto jika belum tersedia."""

    FOLDER_FOTO_PROFIL.mkdir(
        parents=True,
        exist_ok=True,
    )


def _validasi_nama_file_foto(nama_file):
    """Memastikan ekstensi foto diperbolehkan."""

    if not nama_file:
        raise ValidationError(
            "File foto tidak ditemukan."
        )

    nama = Path(
        str(nama_file)
    ).name

    ekstensi = Path(
        nama
    ).suffix.lower()

    if ekstensi not in EKSTENSI_FOTO_DIIJINKAN:
        raise ValidationError(
            "Format foto tidak didukung. "
            "Gunakan JPG, JPEG, PNG, atau WEBP."
        )

    return nama


def ambil_foto_profil():
    """Mengambil path foto profil pengguna saat ini."""

    pengguna = _pengguna_login()

    data = db.fetch_one(
        """
        SELECT foto_profil
        FROM users
        WHERE user_id = %s
        """,
        (
            pengguna.get("user_id"),
        ),
    )

    if data is None:
        raise ValidationError(
            "Akun pengguna tidak ditemukan."
        )

    return data["foto_profil"]


def simpan_foto_profil(path_file):
    """Menyimpan foto profil ke folder aplikasi."""

    pengguna = _pengguna_login()

    path_asal = Path(path_file)

    if not path_asal.exists() or not path_asal.is_file():
        raise ValidationError(
            "File foto tidak ditemukan."
        )

    _validasi_nama_file_foto(
        path_asal.name
    )

    _siapkan_folder_foto()

    user_id = pengguna.get("user_id")

    nama_file_baru = (
        f"user_{user_id}"
        f"{path_asal.suffix.lower()}"
    )

    path_tujuan = (
        FOLDER_FOTO_PROFIL /
        nama_file_baru
    )

    # Hapus file lama dengan ekstensi berbeda.
    for ekstensi in EKSTENSI_FOTO_DIIJINKAN:

        foto_lama = (
            FOLDER_FOTO_PROFIL /
            f"user_{user_id}{ekstensi}"
        )

        if (
            foto_lama.exists()
            and foto_lama != path_tujuan
        ):
            try:
                foto_lama.unlink()
            except OSError:
                pass

    try:
        path_tujuan.write_bytes(
            path_asal.read_bytes()
        )
    except OSError as exc:
        raise ValidationError(
            "Foto gagal disimpan ke folder aplikasi."
        ) from exc

    path_db = str(
        Path("uploads")
        / "profile"
        / nama_file_baru
    ).replace("\\", "/")

    db.execute(
        """
        UPDATE users
        SET foto_profil = %s
        WHERE user_id = %s
        """,
        (
            path_db,
            user_id,
        ),
    )

    return path_db


def hapus_foto_profil():
    """Menghapus foto profil pengguna saat ini."""

    pengguna = _pengguna_login()

    user_id = pengguna.get(
        "user_id"
    )

    data = db.fetch_one(
        """
        SELECT foto_profil
        FROM users
        WHERE user_id = %s
        """,
        (user_id,),
    )

    if data is None:
        raise ValidationError(
            "Akun pengguna tidak ditemukan."
        )

    foto_profil = data["foto_profil"]

    if foto_profil:

        path_foto = (
            BASE_DIR /
            foto_profil
        )

        # Keamanan:
        # hanya file di uploads/profile
        # yang boleh dihapus.
        try:
            path_foto.resolve().relative_to(
                FOLDER_FOTO_PROFIL.resolve()
            )
        except ValueError:
            path_foto = None

        if (
            path_foto
            and path_foto.exists()
            and path_foto.is_file()
        ):
            try:
                path_foto.unlink()
            except OSError:
                pass

    db.execute(
        """
        UPDATE users
        SET foto_profil = NULL
        WHERE user_id = %s
        """,
        (user_id,),
    )

    return True
