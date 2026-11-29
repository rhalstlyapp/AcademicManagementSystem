"""CRUD data jurusan.

Jurusan menjadi induk program studi pada database SIAKAD.
Seluruh operasi master jurusan hanya dapat dilakukan oleh ADMIN.
"""

from database import connection as db
from utils.permissions import ADMIN, require_role
from utils.validators import (
    ValidationError,
    cek_id,
    cek_teks,
    cek_wajib,
    pola_cari,
)


@require_role(ADMIN)
def daftar_jurusan():
    """Mengambil seluruh jurusan."""
    return db.fetch_all(
        """
        SELECT jurusan_id, kode_jurusan, nama_jurusan
        FROM jurusan
        ORDER BY nama_jurusan
        """
    )


@require_role(ADMIN)
def cari_jurusan(keyword):
    """Mencari jurusan berdasarkan kode atau nama."""
    keyword = pola_cari(keyword)
    return db.fetch_all(
        """
        SELECT jurusan_id, kode_jurusan, nama_jurusan
        FROM jurusan
        WHERE kode_jurusan LIKE %s
           OR nama_jurusan LIKE %s
        ORDER BY nama_jurusan
        """,
        (keyword, keyword),
    )


@require_role(ADMIN)
def ambil_jurusan(jurusan_id):
    """Mengambil satu jurusan berdasarkan ID."""
    jurusan_id = cek_id(jurusan_id, "ID Jurusan")
    row = db.fetch_one(
        """
        SELECT jurusan_id, kode_jurusan, nama_jurusan
        FROM jurusan
        WHERE jurusan_id = %s
        """,
        (jurusan_id,),
    )
    if row is None:
        raise ValidationError("Jurusan tidak ditemukan.")
    return row


@require_role(ADMIN)
def tambah_jurusan(kode_jurusan, nama_jurusan):
    """Menambahkan jurusan baru."""
    cek_wajib(kode_jurusan, "Kode jurusan")
    kode_jurusan = str(kode_jurusan).strip().upper()
    nama_jurusan = cek_teks(nama_jurusan, "Nama jurusan", 100)

    if db.fetch_one(
        "SELECT jurusan_id FROM jurusan WHERE kode_jurusan = %s",
        (kode_jurusan,),
    ) is not None:
        raise ValidationError("Kode jurusan sudah digunakan.")

    return db.execute(
        """
        INSERT INTO jurusan (kode_jurusan, nama_jurusan)
        VALUES (%s, %s)
        """,
        (kode_jurusan, nama_jurusan),
    )


@require_role(ADMIN)
def ubah_jurusan(jurusan_id, kode_jurusan, nama_jurusan):
    """Mengubah data jurusan."""
    jurusan_id = cek_id(jurusan_id, "ID Jurusan")
    cek_wajib(kode_jurusan, "Kode jurusan")
    kode_jurusan = str(kode_jurusan).strip().upper()
    nama_jurusan = cek_teks(nama_jurusan, "Nama jurusan", 100)

    if db.fetch_one(
        "SELECT jurusan_id FROM jurusan WHERE jurusan_id = %s",
        (jurusan_id,),
    ) is None:
        raise ValidationError("Jurusan tidak ditemukan.")

    if db.fetch_one(
        """
        SELECT jurusan_id
        FROM jurusan
        WHERE kode_jurusan = %s AND jurusan_id <> %s
        """,
        (kode_jurusan, jurusan_id),
    ) is not None:
        raise ValidationError("Kode jurusan sudah digunakan.")

    db.execute(
        """
        UPDATE jurusan
        SET kode_jurusan = %s, nama_jurusan = %s
        WHERE jurusan_id = %s
        """,
        (kode_jurusan, nama_jurusan, jurusan_id),
    )
    return True


@require_role(ADMIN)
def hapus_jurusan(jurusan_id):
    """Menghapus jurusan yang belum memiliki program studi."""
    jurusan_id = cek_id(jurusan_id, "ID Jurusan")

    if db.fetch_one(
        "SELECT jurusan_id FROM jurusan WHERE jurusan_id = %s",
        (jurusan_id,),
    ) is None:
        raise ValidationError("Jurusan tidak ditemukan.")

    jumlah_prodi = db.fetch_one(
        """
        SELECT COUNT(*) AS jumlah
        FROM program_studi
        WHERE jurusan_id = %s
        """,
        (jurusan_id,),
    )

    if jumlah_prodi["jumlah"] > 0:
        raise ValidationError(
            "Jurusan tidak dapat dihapus karena masih memiliki program studi."
        )

    db.execute(
        "DELETE FROM jurusan WHERE jurusan_id = %s",
        (jurusan_id,),
    )
    return True
