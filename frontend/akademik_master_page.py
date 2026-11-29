"""Halaman IPS, IPK, dan transkrip mahasiswa."""
import tkinter as tk
from tkinter import messagebox, ttk

import mysql.connector

from assets.colors import BG_COLOR, TEXT_DARK
from backend import ipk, mahasiswa
from utils.validators import AppError


def tampilkan_transkrip(parent, user):
    """Menampilkan halaman IPS, IPK, dan transkrip."""
    for widget in parent.winfo_children():
        widget.destroy()

    tk.Label(
        parent,
        text="Transkrip & IPK",
        font=("Segoe UI", 20, "bold"),
        bg=BG_COLOR,
        fg=TEXT_DARK,
    ).pack(anchor="w", pady=(0, 12))

    # ==========================================================
    # Pemilihan mahasiswa
    # ==========================================================

    pilihan = None
    nims = []

    # Mahasiswa melihat data miliknya sendiri.
    selected_nim = user.get("nim")

    # Admin dan dosen dapat memilih mahasiswa.
    if user["role"] in ("admin", "dosen"):
        try:
            rows = mahasiswa.daftar()
        except (AppError, mysql.connector.Error) as err:
            messagebox.showerror(
                "Data mahasiswa",
                str(err),
                parent=parent,
            )
            return

        if not rows:
            tk.Label(
                parent,
                text="Belum ada data mahasiswa.",
                bg=BG_COLOR,
                fg=TEXT_DARK,
            ).pack(anchor="w")
            return

        pilihan = ttk.Combobox(
            parent,
            state="readonly",
            width=58,
            values=[
                f"{row['nim']} - {row['nama_lengkap']}"
                for row in rows
            ],
        )
        pilihan.pack(anchor="w", pady=(0, 12))
        pilihan.current(0)

        # Backend ipk.ringkasan() membutuhkan NIM,
        # bukan mahasiswa_id.
        nims = [row["nim"] for row in rows]

        selected_nim = nims[0]

    # ==========================================================
    # Ringkasan IPS
    # ==========================================================

    ringkasan = tk.Frame(
        parent,
        bg=BG_COLOR,
    )
    ringkasan.pack(
        fill="x",
        pady=(0, 14),
    )

    columns = (
        "semester",
        "sks",
        "lulus",
        "ips",
    )

    tabel_ips = ttk.Treeview(
        ringkasan,
        columns=columns,
        show="headings",
        height=5,
    )

    for col, label, width in (
        ("semester", "Semester", 150),
        ("sks", "SKS Diambil", 110),
        ("lulus", "SKS Lulus", 100),
        ("ips", "IPS", 90),
    ):
        tabel_ips.heading(
            col,
            text=label,
        )
        tabel_ips.column(
            col,
            width=width,
            anchor="center",
        )

    tabel_ips.pack(
        side="left",
        fill="x",
        expand=True,
    )

    # ==========================================================
    # Nilai IPK
    # ==========================================================

    nilai_ipk = tk.Label(
        ringkasan,
        text="IPK\n-",
        font=("Segoe UI", 17, "bold"),
        bg="#EFE8DD",
        padx=24,
        pady=18,
    )
    nilai_ipk.pack(
        side="left",
        padx=(14, 0),
        fill="y",
    )

    # ==========================================================
    # Tabel daftar nilai
    # ==========================================================

    tk.Label(
        parent,
        text="Daftar Nilai",
        font=("Segoe UI", 14, "bold"),
        bg=BG_COLOR,
        fg=TEXT_DARK,
    ).pack(
        anchor="w",
        pady=(0, 8),
    )

    cols = (
        "semester",
        "kode",
        "mata_kuliah",
        "sks",
        "angka",
        "huruf",
        "status",
    )

    tabel_nilai = ttk.Treeview(
        parent,
        columns=cols,
        show="headings",
        height=13,
    )

    headings = {
        "semester": ("Semester", 100),
        "kode": ("Kode", 95),
        "mata_kuliah": ("Mata Kuliah", 240),
        "sks": ("SKS", 55),
        "angka": ("Nilai", 75),
        "huruf": ("Huruf", 65),
        "status": ("Status", 120),
    }

    for col in cols:
        title, width = headings[col]

        tabel_nilai.heading(
            col,
            text=title,
        )

        tabel_nilai.column(
            col,
            width=width,
            anchor="w",
        )

    tabel_nilai.pack(
        fill="both",
        expand=True,
    )

    # ==========================================================
    # Memuat data transkrip
    # ==========================================================

    def muat(event=None):
        """Memuat IPS, IPK, dan daftar nilai berdasarkan NIM."""
        nonlocal selected_nim

        # ------------------------------------------------------
        # Tentukan NIM yang akan digunakan.
        #
        # Mahasiswa:
        #     menggunakan NIM dari session/user.
        #
        # Admin/Dosen:
        #     menggunakan NIM dari mahasiswa yang dipilih.
        # ------------------------------------------------------

        if pilihan is not None:
            index = pilihan.current()

            if index < 0 or index >= len(nims):
                return

            selected_nim = nims[index]

        if not selected_nim:
            messagebox.showerror(
                "Transkrip",
                "NIM mahasiswa tidak tersedia.",
                parent=parent,
            )
            return

        # ------------------------------------------------------
        # Bersihkan tabel sebelum memuat data baru.
        # ------------------------------------------------------

        for table in (
            tabel_ips,
            tabel_nilai,
        ):
            for item in table.get_children():
                table.delete(item)

        # ------------------------------------------------------
        # Ambil seluruh data transkrip.
        #
        # ringkasan() membutuhkan NIM:
        #
        #     ipk.ringkasan(nim)
        #
        # BUKAN:
        #
        #     ipk.ringkasan(mahasiswa_id)
        # ------------------------------------------------------

        try:
            data = ipk.ringkasan(selected_nim)

        except AppError as err:
            messagebox.showerror(
                "Transkrip",
                str(err),
                parent=parent,
            )
            return

        except mysql.connector.Error as err:
            messagebox.showerror(
                "Database",
                (
                    "Gagal memuat transkrip. "
                    "Pastikan database/triggers_views.sql "
                    "sudah dijalankan.\n\n"
                    f"{err}"
                ),
                parent=parent,
            )
            return

        # ======================================================
        # Tampilkan IPK
        # ======================================================

        stat = data["ipk"]

        nilai_ipk.config(
            text=(
                f"IPK\n"
                f"{stat['ipk'] if stat else '-'}"
            )
        )

        # ======================================================
        # Tampilkan IPS per semester
        # ======================================================

        for item in data["ips"]:
            tabel_ips.insert(
                "",
                "end",
                values=(
                    item["kode_semester"],
                    item["sks_diambil"],
                    item["sks_lulus"],
                    item["ips"],
                ),
            )

        # ======================================================
        # Tampilkan daftar nilai
        # ======================================================

        for item in data["transkrip"]:
            tabel_nilai.insert(
                "",
                "end",
                values=(
                    item["kode_semester"],
                    item["kode_mk"],
                    item["nama_mk"],
                    item["sks"],
                    item["nilai_akhir"],
                    item["huruf_mutu"],
                    item["status_kelulusan"],
                ),
            )

    # ==========================================================
    # Tombol muat transkrip
    # ==========================================================

    ttk.Button(
        parent,
        text="Muat Transkrip",
        command=muat,
    ).pack(
        anchor="w",
        pady=(8, 0),
    )

    # Admin/Dosen otomatis memuat ulang ketika mahasiswa
    # pada Combobox diganti.
    if pilihan is not None:
        pilihan.bind(
            "<<ComboboxSelected>>",
            muat,
        )

    # Muat data pertama kali ketika halaman dibuka.
    muat()
