"""CRUD master kurikulum akademik.

Kurikulum menjadi induk mata kuliah dan terikat ke satu program studi.
Seluruh operasi hanya dapat dilakukan oleh ADMIN.
"""
from database import connection as db
from utils.permissions import ADMIN, require_role
from utils.validators import ValidationError, cek_angkatan, cek_id, cek_teks, cek_wajib


@require_role(ADMIN)
def daftar(prodi_id=None):
    sql = (
        "SELECT k.kurikulum_id, k.prodi_id, k.nama_kurikulum, "
        "k.tahun_berlaku, k.is_aktif, p.kode_prodi, p.nama_prodi "
        "FROM kurikulum k "
        "JOIN program_studi p ON p.prodi_id = k.prodi_id"
    )
    params = ()
    if prodi_id is not None:
        prodi_id = cek_id(prodi_id, "Program studi")
        sql += " WHERE k.prodi_id = %s"
        params = (prodi_id,)
    return db.fetch_all(sql + " ORDER BY p.nama_prodi, k.tahun_berlaku DESC", params)


@require_role(ADMIN)
def tambah(prodi_id, nama_kurikulum, tahun_berlaku, is_aktif=False):
    prodi_id = cek_id(prodi_id, "Program studi")
    nama_kurikulum = cek_teks(nama_kurikulum, "Nama kurikulum", 100)
    tahun_berlaku = cek_angkatan(tahun_berlaku)

    if db.fetch_one(
        "SELECT prodi_id FROM program_studi WHERE prodi_id = %s",
        (prodi_id,),
    ) is None:
        raise ValidationError("Program studi tidak ditemukan.")

    if db.fetch_one(
        "SELECT kurikulum_id FROM kurikulum "
        "WHERE prodi_id = %s AND tahun_berlaku = %s",
        (prodi_id, tahun_berlaku),
    ) is not None:
        raise ValidationError("Kurikulum untuk prodi dan tahun tersebut sudah ada.")

    with db.db_cursor(commit=True) as cur:
        if is_aktif:
            cur.execute(
                "UPDATE kurikulum SET is_aktif = FALSE WHERE prodi_id = %s",
                (prodi_id,),
            )
        cur.execute(
            "INSERT INTO kurikulum "
            "(prodi_id, nama_kurikulum, tahun_berlaku, is_aktif) "
            "VALUES (%s, %s, %s, %s)",
            (prodi_id, nama_kurikulum, tahun_berlaku, bool(is_aktif)),
        )
        return cur.lastrowid


@require_role(ADMIN)
def ubah(kurikulum_id, prodi_id, nama_kurikulum, tahun_berlaku, is_aktif=False):
    kurikulum_id = cek_id(kurikulum_id, "Kurikulum")
    prodi_id = cek_id(prodi_id, "Program studi")
    nama_kurikulum = cek_teks(nama_kurikulum, "Nama kurikulum", 100)
    tahun_berlaku = cek_angkatan(tahun_berlaku)

    if db.fetch_one(
        "SELECT kurikulum_id FROM kurikulum WHERE kurikulum_id = %s",
        (kurikulum_id,),
    ) is None:
        raise ValidationError("Kurikulum tidak ditemukan.")

    if db.fetch_one(
        "SELECT prodi_id FROM program_studi WHERE prodi_id = %s",
        (prodi_id,),
    ) is None:
        raise ValidationError("Program studi tidak ditemukan.")

    if db.fetch_one(
        "SELECT kurikulum_id FROM kurikulum "
        "WHERE prodi_id = %s AND tahun_berlaku = %s AND kurikulum_id <> %s",
        (prodi_id, tahun_berlaku, kurikulum_id),
    ) is not None:
        raise ValidationError("Kurikulum untuk prodi dan tahun tersebut sudah ada.")

    with db.db_cursor(commit=True) as cur:
        if is_aktif:
            cur.execute(
                "UPDATE kurikulum SET is_aktif = FALSE WHERE prodi_id = %s",
                (prodi_id,),
            )
        cur.execute(
            "UPDATE kurikulum SET prodi_id = %s, nama_kurikulum = %s, "
            "tahun_berlaku = %s, is_aktif = %s WHERE kurikulum_id = %s",
            (prodi_id, nama_kurikulum, tahun_berlaku, bool(is_aktif), kurikulum_id),
        )


@require_role(ADMIN)
def aktifkan(kurikulum_id):
    kurikulum_id = cek_id(kurikulum_id, "Kurikulum")
    row = db.fetch_one(
        "SELECT prodi_id FROM kurikulum WHERE kurikulum_id = %s",
        (kurikulum_id,),
    )
    if row is None:
        raise ValidationError("Kurikulum tidak ditemukan.")

    with db.db_cursor(commit=True) as cur:
        cur.execute(
            "UPDATE kurikulum SET is_aktif = FALSE WHERE prodi_id = %s",
            (row["prodi_id"],),
        )
        cur.execute(
            "UPDATE kurikulum SET is_aktif = TRUE WHERE kurikulum_id = %s",
            (kurikulum_id,),
        )


@require_role(ADMIN)
def hapus(kurikulum_id):
    kurikulum_id = cek_id(kurikulum_id, "Kurikulum")
    row = db.fetch_one(
        "SELECT is_aktif FROM kurikulum WHERE kurikulum_id = %s",
        (kurikulum_id,),
    )
    if row is None:
        raise ValidationError("Kurikulum tidak ditemukan.")
    if row["is_aktif"]:
        raise ValidationError("Kurikulum aktif tidak dapat dihapus.")

    references = db.fetch_one(
        "SELECT COUNT(*) AS jumlah FROM mata_kuliah WHERE kurikulum_id = %s",
        (kurikulum_id,),
    )
    if references["jumlah"]:
        raise ValidationError("Kurikulum sudah memiliki mata kuliah dan tidak dapat dihapus.")

    db.execute(
        "DELETE FROM kurikulum WHERE kurikulum_id = %s",
        (kurikulum_id,),
    )
