"""Halaman Master Akademik untuk ADMIN.

Mengelola:
- Program Studi
- Kurikulum
- Mata Kuliah
- Semester Akademik

Halaman ini sengaja menjadi satu entry point karena menu utama
mengarah ke fungsi tampilkan_master(parent).
"""
import tkinter as tk
from tkinter import messagebox, ttk

import mysql.connector

from assets import colors as c
from backend import jurusan, kurikulum, mata_kuliah, prodi, semester
from utils.validators import AppError


def tampilkan_master(parent):
    """Menampilkan halaman master akademik."""
    for widget in parent.winfo_children():
        widget.destroy()

    halaman = tk.Frame(parent, bg=c.BG_COLOR)
    halaman.columnconfigure(0, weight=1)
    halaman.rowconfigure(1, weight=1)

    tk.Label(
        halaman,
        text="Master Akademik",
        font=c.FONT_TITLE,
        bg=c.BG_COLOR,
        fg=c.TEXT_DARK,
    ).grid(row=0, column=0, sticky="w", pady=(0, 16))

    style = ttk.Style()
    try:
        style.configure(
            "Academic.TNotebook",
            background=c.BG_COLOR,
            borderwidth=0,
        )
        style.configure(
            "Academic.TNotebook.Tab",
            padding=(16, 8),
            font=c.FONT_BOLD,
        )
        style.map(
            "Academic.TNotebook.Tab",
            background=[
                ("selected", c.TAB_ACTIVE_BG),
                ("!selected", c.TAB_IDLE_BG),
            ],
            foreground=[
                ("selected", "#FFFFFF"),
                ("!selected", c.TEXT_DARK),
            ],
        )
    except tk.TclError:
        pass

    notebook = ttk.Notebook(halaman, style="Academic.TNotebook")
    notebook.grid(row=1, column=0, sticky="nsew")

    tabs = {
        "Program Studi": tk.Frame(notebook, bg=c.BG_COLOR),
        "Kurikulum": tk.Frame(notebook, bg=c.BG_COLOR),
        "Mata Kuliah": tk.Frame(notebook, bg=c.BG_COLOR),
        "Semester": tk.Frame(notebook, bg=c.BG_COLOR),
    }

    for nama, frame in tabs.items():
        notebook.add(frame, text=nama)

    def error_box(judul, err):
        messagebox.showerror(judul, str(err), parent=halaman)

    def db_error_box(judul, err):
        messagebox.showerror(
            judul,
            f"Gagal mengakses database.\n\n{err}",
            parent=halaman,
        )

    # =========================================================
    # PROGRAM STUDI
    # =========================================================
    frame = tabs["Program Studi"]
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(1, weight=1)

    prodi_form = tk.LabelFrame(
        frame,
        text="Data Program Studi",
        bg=c.CARD_BG,
        fg=c.TEXT_DARK,
        font=c.FONT_BOLD,
        padx=12,
        pady=12,
    )
    prodi_form.grid(row=0, column=0, sticky="ew", pady=(0, 12))

    jurusan_var = tk.StringVar()
    kode_prodi_var = tk.StringVar()
    nama_prodi_var = tk.StringVar()
    jenjang_var = tk.StringVar(value="D3")

    jurusan_rows = []
    prodi_rows = []
    selected_prodi_id = [None]

    def make_entry(parent_, row, label, variable, width=28):
        tk.Label(
            parent_,
            text=label,
            bg=c.CARD_BG,
            fg=c.TEXT_DARK,
            font=c.FONT_BODY,
        ).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=5)
        entry = ttk.Entry(parent_, textvariable=variable, width=width)
        entry.grid(row=row, column=1, sticky="w", pady=5)
        return entry

    tk.Label(
        prodi_form,
        text="Jurusan",
        bg=c.CARD_BG,
        fg=c.TEXT_DARK,
        font=c.FONT_BODY,
    ).grid(row=0, column=0, sticky="w", padx=(0, 8), pady=5)

    jurusan_combo = ttk.Combobox(
        prodi_form,
        textvariable=jurusan_var,
        state="readonly",
        width=26,
    )
    jurusan_combo.grid(row=0, column=1, sticky="w", pady=5)

    make_entry(prodi_form, 1, "Kode Prodi", kode_prodi_var)
    make_entry(prodi_form, 2, "Nama Prodi", nama_prodi_var)

    tk.Label(
        prodi_form,
        text="Jenjang",
        bg=c.CARD_BG,
        fg=c.TEXT_DARK,
        font=c.FONT_BODY,
    ).grid(row=3, column=0, sticky="w", padx=(0, 8), pady=5)

    jenjang_combo = ttk.Combobox(
        prodi_form,
        textvariable=jenjang_var,
        values=("D3", "D4"),
        state="readonly",
        width=10,
    )
    jenjang_combo.grid(row=3, column=1, sticky="w", pady=5)

    prodi_buttons = tk.Frame(prodi_form, bg=c.CARD_BG)
    prodi_buttons.grid(row=0, column=2, rowspan=4, padx=(24, 0), sticky="n")

    prodi_tree = ttk.Treeview(
        frame,
        columns=("kode", "nama", "jenjang", "jurusan"),
        show="headings",
    )
    for col, title, width in (
        ("kode", "Kode", 100),
        ("nama", "Nama Program Studi", 260),
        ("jenjang", "Jenjang", 80),
        ("jurusan", "Jurusan", 220),
    ):
        prodi_tree.heading(col, text=title)
        prodi_tree.column(col, width=width, anchor="w")
    prodi_tree.grid(row=1, column=0, sticky="nsew")

    def refresh_jurusan():
        nonlocal jurusan_rows
        try:
            jurusan_rows = jurusan.daftar_jurusan()
            jurusan_combo["values"] = [
                f"{r['kode_jurusan']} - {r['nama_jurusan']}"
                for r in jurusan_rows
            ]
        except (AppError, mysql.connector.Error) as err:
            error_box("Jurusan", err)

    def clear_prodi():
        selected_prodi_id[0] = None
        jurusan_var.set("")
        kode_prodi_var.set("")
        nama_prodi_var.set("")
        jenjang_var.set("D3")

    def refresh_prodi():
        nonlocal prodi_rows
        try:
            prodi_rows = prodi.daftar_prodi()
            for item in prodi_tree.get_children():
                prodi_tree.delete(item)
            for r in prodi_rows:
                prodi_tree.insert(
                    "",
                    "end",
                    iid=str(r["prodi_id"]),
                    values=(
                        r["kode_prodi"],
                        r["nama_prodi"],
                        r["jenjang"],
                        r["nama_jurusan"],
                    ),
                )
        except (AppError, mysql.connector.Error) as err:
            if isinstance(err, AppError):
                error_box("Program Studi", err)
            else:
                db_error_box("Program Studi", err)

    def pilih_prodi(event=None):
        item = prodi_tree.focus()
        if not item:
            return
        row = next((r for r in prodi_rows if str(r["prodi_id"]) == item), None)
        if not row:
            return
        selected_prodi_id[0] = row["prodi_id"]
        jurusan_var.set(
            f"{row['kode_jurusan']} - {row['nama_jurusan']}"
        )
        kode_prodi_var.set(row["kode_prodi"])
        nama_prodi_var.set(row["nama_prodi"])
        jenjang_var.set(row["jenjang"])

    def simpan_prodi():
        try:
            jurusan_index = jurusan_combo.current()
            if jurusan_index < 0:
                raise AppError("Jurusan wajib dipilih.")
            jurusan_id = jurusan_rows[jurusan_index]["jurusan_id"]

            if selected_prodi_id[0] is None:
                prodi.tambah_prodi(
                    jurusan_id,
                    kode_prodi_var.get(),
                    nama_prodi_var.get(),
                    jenjang_var.get(),
                )
            else:
                prodi.ubah_prodi(
                    selected_prodi_id[0],
                    jurusan_id,
                    kode_prodi_var.get(),
                    nama_prodi_var.get(),
                    jenjang_var.get(),
                )
            refresh_prodi()
            refresh_kur_prodi_combo()
            refresh_kur()
            refresh_mk_kur_combo()
            clear_prodi()
        except (AppError, mysql.connector.Error) as err:
            error_box("Program Studi", err)

    def hapus_prodi_terpilih():
        if selected_prodi_id[0] is None:
            messagebox.showwarning(
                "Program Studi",
                "Pilih data yang ingin dihapus.",
                parent=halaman,
            )
            return
        if not messagebox.askyesno(
            "Hapus Program Studi",
            "Hapus program studi yang dipilih?",
            parent=halaman,
        ):
            return
        try:
            prodi.hapus_prodi(selected_prodi_id[0])
            refresh_prodi()
            clear_prodi()
        except (AppError, mysql.connector.Error) as err:
            error_box("Program Studi", err)

    ttk.Button(
        prodi_buttons,
        text="Simpan",
        command=simpan_prodi,
    ).pack(fill="x", pady=3)
    ttk.Button(
        prodi_buttons,
        text="Baru",
        command=clear_prodi,
    ).pack(fill="x", pady=3)
    ttk.Button(
        prodi_buttons,
        text="Hapus",
        command=hapus_prodi_terpilih,
    ).pack(fill="x", pady=3)

    prodi_tree.bind("<<TreeviewSelect>>", pilih_prodi)

    # =========================================================
    # KURIKULUM
    # =========================================================
    frame = tabs["Kurikulum"]
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(1, weight=1)

    kur_form = tk.LabelFrame(
        frame,
        text="Data Kurikulum",
        bg=c.CARD_BG,
        fg=c.TEXT_DARK,
        font=c.FONT_BOLD,
        padx=12,
        pady=12,
    )
    kur_form.grid(row=0, column=0, sticky="ew", pady=(0, 12))

    kur_prodi_var = tk.StringVar()
    kur_nama_var = tk.StringVar()
    kur_tahun_var = tk.StringVar()
    kur_aktif_var = tk.BooleanVar(value=False)

    tk.Label(kur_form, text="Program Studi", bg=c.CARD_BG, fg=c.TEXT_DARK).grid(
        row=0, column=0, sticky="w", padx=(0, 8), pady=5
    )
    kur_prodi_combo = ttk.Combobox(
        kur_form, textvariable=kur_prodi_var, state="readonly", width=32
    )
    kur_prodi_combo.grid(row=0, column=1, sticky="w", pady=5)

    make_entry(kur_form, 1, "Nama Kurikulum", kur_nama_var, 34)
    make_entry(kur_form, 2, "Tahun Berlaku", kur_tahun_var, 12)

    tk.Checkbutton(
        kur_form,
        text="Jadikan aktif untuk prodi ini",
        variable=kur_aktif_var,
        bg=c.CARD_BG,
        fg=c.TEXT_DARK,
        activebackground=c.CARD_BG,
        selectcolor=c.CARD_BG,
    ).grid(row=3, column=1, sticky="w", pady=5)

    kur_buttons = tk.Frame(kur_form, bg=c.CARD_BG)
    kur_buttons.grid(row=0, column=2, rowspan=4, padx=(24, 0), sticky="n")

    kur_tree = ttk.Treeview(
        frame,
        columns=("prodi", "nama", "tahun", "aktif"),
        show="headings",
    )
    for col, title, width in (
        ("prodi", "Prodi", 180),
        ("nama", "Nama Kurikulum", 280),
        ("tahun", "Tahun", 80),
        ("aktif", "Status", 90),
    ):
        kur_tree.heading(col, text=title)
        kur_tree.column(col, width=width, anchor="w")
    kur_tree.grid(row=1, column=0, sticky="nsew")

    kur_rows = []
    selected_kur_id = [None]

    def refresh_kur_prodi_combo():
        kur_prodi_combo["values"] = [
            f"{r['kode_prodi']} - {r['nama_prodi']}"
            for r in prodi_rows
        ]

    def clear_kur():
        selected_kur_id[0] = None
        kur_prodi_var.set("")
        kur_nama_var.set("")
        kur_tahun_var.set("")
        kur_aktif_var.set(False)

    def refresh_kur():
        nonlocal kur_rows
        try:
            kur_rows = kurikulum.daftar()
            for item in kur_tree.get_children():
                kur_tree.delete(item)
            for r in kur_rows:
                kur_tree.insert(
                    "",
                    "end",
                    iid=str(r["kurikulum_id"]),
                    values=(
                        f"{r['kode_prodi']} - {r['nama_prodi']}",
                        r["nama_kurikulum"],
                        r["tahun_berlaku"],
                        "Aktif" if r["is_aktif"] else "Tidak aktif",
                    ),
                )
        except (AppError, mysql.connector.Error) as err:
            error_box("Kurikulum", err)

    def pilih_kur(event=None):
        item = kur_tree.focus()
        if not item:
            return
        row = next((r for r in kur_rows if str(r["kurikulum_id"]) == item), None)
        if not row:
            return
        selected_kur_id[0] = row["kurikulum_id"]
        kur_prodi_var.set(f"{row['kode_prodi']} - {row['nama_prodi']}")
        kur_nama_var.set(row["nama_kurikulum"])
        kur_tahun_var.set(str(row["tahun_berlaku"]))
        kur_aktif_var.set(bool(row["is_aktif"]))

    def simpan_kur():
        try:
            index = kur_prodi_combo.current()
            if index < 0:
                raise AppError("Program studi wajib dipilih.")
            prodi_id = prodi_rows[index]["prodi_id"]

            if selected_kur_id[0] is None:
                kurikulum.tambah(
                    prodi_id,
                    kur_nama_var.get(),
                    kur_tahun_var.get(),
                    kur_aktif_var.get(),
                )
            else:
                kurikulum.ubah(
                    selected_kur_id[0],
                    prodi_id,
                    kur_nama_var.get(),
                    kur_tahun_var.get(),
                    kur_aktif_var.get(),
                )
            refresh_kur()
            refresh_mk_kur_combo()
            clear_kur()
        except (AppError, mysql.connector.Error) as err:
            error_box("Kurikulum", err)

    def aktifkan_kur():
        if selected_kur_id[0] is None:
            messagebox.showwarning("Kurikulum", "Pilih kurikulum terlebih dahulu.", parent=halaman)
            return
        try:
            kurikulum.aktifkan(selected_kur_id[0])
            refresh_kur()
        except (AppError, mysql.connector.Error) as err:
            error_box("Kurikulum", err)

    def hapus_kur():
        if selected_kur_id[0] is None:
            messagebox.showwarning("Kurikulum", "Pilih kurikulum terlebih dahulu.", parent=halaman)
            return
        if not messagebox.askyesno("Hapus Kurikulum", "Hapus kurikulum yang dipilih?", parent=halaman):
            return
        try:
            kurikulum.hapus(selected_kur_id[0])
            refresh_kur()
            clear_kur()
        except (AppError, mysql.connector.Error) as err:
            error_box("Kurikulum", err)

    ttk.Button(kur_buttons, text="Simpan", command=simpan_kur).pack(fill="x", pady=3)
    ttk.Button(kur_buttons, text="Aktifkan", command=aktifkan_kur).pack(fill="x", pady=3)
    ttk.Button(kur_buttons, text="Baru", command=clear_kur).pack(fill="x", pady=3)
    ttk.Button(kur_buttons, text="Hapus", command=hapus_kur).pack(fill="x", pady=3)
    kur_tree.bind("<<TreeviewSelect>>", pilih_kur)

    # =========================================================
    # MATA KULIAH
    # =========================================================
    frame = tabs["Mata Kuliah"]
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(1, weight=1)

    mk_form = tk.LabelFrame(
        frame,
        text="Data Mata Kuliah",
        bg=c.CARD_BG,
        fg=c.TEXT_DARK,
        font=c.FONT_BOLD,
        padx=12,
        pady=12,
    )
    mk_form.grid(row=0, column=0, sticky="ew", pady=(0, 12))

    mk_kur_var = tk.StringVar()
    mk_kode_var = tk.StringVar()
    mk_nama_var = tk.StringVar()
    mk_sks_var = tk.StringVar(value="3")
    mk_semester_var = tk.StringVar(value="1")
    mk_jenis_var = tk.StringVar(value="Wajib")

    labels = (
        ("Kurikulum", mk_kur_var),
        ("Kode MK", mk_kode_var),
        ("Nama MK", mk_nama_var),
        ("SKS", mk_sks_var),
        ("Semester Paket", mk_semester_var),
        ("Jenis", mk_jenis_var),
    )

    mk_kur_combo = ttk.Combobox(
        mk_form, textvariable=mk_kur_var, state="readonly", width=34
    )
    tk.Label(mk_form, text="Kurikulum", bg=c.CARD_BG, fg=c.TEXT_DARK).grid(
        row=0, column=0, sticky="w", padx=(0, 8), pady=5
    )
    mk_kur_combo.grid(row=0, column=1, sticky="w", pady=5)

    for row, (label, variable) in enumerate(labels[1:], start=1):
        if label == "Jenis":
            widget = ttk.Combobox(
                mk_form, textvariable=variable,
                values=("Wajib", "Pilihan"), state="readonly", width=12
            )
        else:
            widget = ttk.Entry(mk_form, textvariable=variable, width=36)
        tk.Label(mk_form, text=label, bg=c.CARD_BG, fg=c.TEXT_DARK).grid(
            row=row, column=0, sticky="w", padx=(0, 8), pady=5
        )
        widget.grid(row=row, column=1, sticky="w", pady=5)

    mk_buttons = tk.Frame(mk_form, bg=c.CARD_BG)
    mk_buttons.grid(row=0, column=2, rowspan=6, padx=(24, 0), sticky="n")

    mk_tree = ttk.Treeview(
        frame,
        columns=("prodi", "kode", "nama", "sks", "semester", "jenis"),
        show="headings",
    )
    for col, title, width in (
        ("prodi", "Prodi", 150),
        ("kode", "Kode", 90),
        ("nama", "Mata Kuliah", 260),
        ("sks", "SKS", 55),
        ("semester", "Sem.", 55),
        ("jenis", "Jenis", 85),
    ):
        mk_tree.heading(col, text=title)
        mk_tree.column(col, width=width, anchor="w")
    mk_tree.grid(row=1, column=0, sticky="nsew")

    mk_rows = []
    mk_kur_rows = []
    selected_mk_id = [None]

    def refresh_mk_kur_combo():
        nonlocal mk_kur_rows
        try:
            mk_kur_rows = kurikulum.daftar()
            mk_kur_combo["values"] = [
                f"{r['kode_prodi']} - {r['nama_prodi']} | {r['nama_kurikulum']} ({r['tahun_berlaku']})"
                for r in mk_kur_rows
            ]
        except (AppError, mysql.connector.Error) as err:
            error_box("Kurikulum", err)

    def clear_mk():
        selected_mk_id[0] = None
        mk_kur_var.set("")
        mk_kode_var.set("")
        mk_nama_var.set("")
        mk_sks_var.set("3")
        mk_semester_var.set("1")
        mk_jenis_var.set("Wajib")

    def refresh_mk():
        nonlocal mk_rows
        try:
            mk_rows = mata_kuliah.daftar()
            for item in mk_tree.get_children():
                mk_tree.delete(item)
            for r in mk_rows:
                mk_tree.insert(
                    "",
                    "end",
                    iid=str(r["mk_id"]),
                    values=(
                        f"{r['kode_prodi']} - {r['nama_prodi']}",
                        r["kode_mk"],
                        r["nama_mk"],
                        r["sks"],
                        r["semester_paket"],
                        r["jenis_mk"],
                    ),
                )
        except (AppError, mysql.connector.Error) as err:
            error_box("Mata Kuliah", err)

    def pilih_mk(event=None):
        item = mk_tree.focus()
        if not item:
            return
        row = next((r for r in mk_rows if str(r["mk_id"]) == item), None)
        if not row:
            return
        selected_mk_id[0] = row["mk_id"]
        mk_kur_var.set(
            f"{row['kode_prodi']} - {row['nama_prodi']} | "
            f"{row['nama_kurikulum']} ({row['tahun_berlaku']})"
        )
        mk_kode_var.set(row["kode_mk"])
        mk_nama_var.set(row["nama_mk"])
        mk_sks_var.set(str(row["sks"]))
        mk_semester_var.set(str(row["semester_paket"]))
        mk_jenis_var.set(row["jenis_mk"])

    def simpan_mk():
        try:
            index = mk_kur_combo.current()
            if index < 0:
                raise AppError("Kurikulum wajib dipilih.")
            kurikulum_id = mk_kur_rows[index]["kurikulum_id"]

            if selected_mk_id[0] is None:
                mata_kuliah.tambah(
                    kurikulum_id,
                    mk_kode_var.get(),
                    mk_nama_var.get(),
                    mk_sks_var.get(),
                    mk_semester_var.get(),
                    mk_jenis_var.get(),
                )
            else:
                mata_kuliah.ubah(
                    selected_mk_id[0],
                    kurikulum_id,
                    mk_kode_var.get(),
                    mk_nama_var.get(),
                    mk_sks_var.get(),
                    mk_semester_var.get(),
                    mk_jenis_var.get(),
                )
            refresh_mk()
            clear_mk()
        except (AppError, mysql.connector.Error) as err:
            error_box("Mata Kuliah", err)

    def hapus_mk():
        if selected_mk_id[0] is None:
            messagebox.showwarning("Mata Kuliah", "Pilih mata kuliah terlebih dahulu.", parent=halaman)
            return
        if not messagebox.askyesno("Hapus Mata Kuliah", "Hapus mata kuliah yang dipilih?", parent=halaman):
            return
        try:
            mata_kuliah.hapus(selected_mk_id[0])
            refresh_mk()
            clear_mk()
        except (AppError, mysql.connector.Error) as err:
            error_box("Mata Kuliah", err)

    ttk.Button(mk_buttons, text="Simpan", command=simpan_mk).pack(fill="x", pady=3)
    ttk.Button(mk_buttons, text="Baru", command=clear_mk).pack(fill="x", pady=3)
    ttk.Button(mk_buttons, text="Hapus", command=hapus_mk).pack(fill="x", pady=3)
    mk_tree.bind("<<TreeviewSelect>>", pilih_mk)

    # =========================================================
    # SEMESTER AKADEMIK
    # =========================================================
    frame = tabs["Semester"]
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(1, weight=1)

    sem_form = tk.LabelFrame(
        frame,
        text="Semester Akademik",
        bg=c.CARD_BG,
        fg=c.TEXT_DARK,
        font=c.FONT_BOLD,
        padx=12,
        pady=12,
    )
    sem_form.grid(row=0, column=0, sticky="ew", pady=(0, 12))

    sem_kode_var = tk.StringVar()
    sem_mulai_var = tk.StringVar()
    sem_selesai_var = tk.StringVar()
    sem_krs_mulai_var = tk.StringVar()
    sem_krs_selesai_var = tk.StringVar()
    sem_aktif_var = tk.BooleanVar(value=False)

    sem_fields = (
        ("Kode Semester", sem_kode_var),
        ("Tanggal Mulai", sem_mulai_var),
        ("Tanggal Selesai", sem_selesai_var),
        ("Mulai KRS", sem_krs_mulai_var),
        ("Selesai KRS", sem_krs_selesai_var),
    )
    for row, (label, variable) in enumerate(sem_fields):
        make_entry(sem_form, row, label, variable, 20)

    tk.Checkbutton(
        sem_form,
        text="Aktif",
        variable=sem_aktif_var,
        bg=c.CARD_BG,
        fg=c.TEXT_DARK,
        activebackground=c.CARD_BG,
        selectcolor=c.CARD_BG,
    ).grid(row=5, column=1, sticky="w", pady=5)

    sem_buttons = tk.Frame(sem_form, bg=c.CARD_BG)
    sem_buttons.grid(row=0, column=2, rowspan=6, padx=(24, 0), sticky="n")

    sem_tree = ttk.Treeview(
        frame,
        columns=("kode", "tahun", "jenis", "mulai", "selesai", "aktif"),
        show="headings",
    )
    for col, title, width in (
        ("kode", "Kode", 80),
        ("tahun", "Tahun Akademik", 120),
        ("jenis", "Jenis", 90),
        ("mulai", "Mulai", 100),
        ("selesai", "Selesai", 100),
        ("aktif", "Status", 90),
    ):
        sem_tree.heading(col, text=title)
        sem_tree.column(col, width=width, anchor="w")
    sem_tree.grid(row=1, column=0, sticky="nsew")

    sem_rows = []
    selected_sem_id = [None]

    def clear_sem():
        selected_sem_id[0] = None
        sem_kode_var.set("")
        sem_mulai_var.set("")
        sem_selesai_var.set("")
        sem_krs_mulai_var.set("")
        sem_krs_selesai_var.set("")
        sem_aktif_var.set(False)

    def refresh_sem():
        nonlocal sem_rows
        try:
            sem_rows = semester.daftar()
            for item in sem_tree.get_children():
                sem_tree.delete(item)
            for r in sem_rows:
                sem_tree.insert(
                    "",
                    "end",
                    iid=str(r["semester_id"]),
                    values=(
                        r["kode_semester"],
                        r["tahun_akademik"],
                        r["jenis"],
                        r["tgl_mulai"],
                        r["tgl_selesai"],
                        "Aktif" if r["is_aktif"] else "Tidak aktif",
                    ),
                )
        except (AppError, mysql.connector.Error) as err:
            error_box("Semester", err)

    def pilih_sem(event=None):
        item = sem_tree.focus()
        if not item:
            return
        row = next((r for r in sem_rows if str(r["semester_id"]) == item), None)
        if not row:
            return
        selected_sem_id[0] = row["semester_id"]
        sem_kode_var.set(str(row["kode_semester"]))
        sem_mulai_var.set(str(row["tgl_mulai"]))
        sem_selesai_var.set(str(row["tgl_selesai"]))
        sem_krs_mulai_var.set(str(row["tgl_mulai_krs"]))
        sem_krs_selesai_var.set(str(row["tgl_selesai_krs"]))
        sem_aktif_var.set(bool(row["is_aktif"]))

    def simpan_sem():
        try:
            if selected_sem_id[0] is not None:
                raise AppError(
                    "Semester yang sudah ada hanya dapat diaktifkan atau dihapus."
                )
            semester.tambah(
                sem_kode_var.get(),
                sem_mulai_var.get(),
                sem_selesai_var.get(),
                sem_krs_mulai_var.get(),
                sem_krs_selesai_var.get(),
                sem_aktif_var.get(),
            )
            refresh_sem()
            clear_sem()
        except (AppError, mysql.connector.Error) as err:
            error_box("Semester", err)

    def aktifkan_sem():
        if selected_sem_id[0] is None:
            messagebox.showwarning("Semester", "Pilih semester terlebih dahulu.", parent=halaman)
            return
        try:
            semester.aktifkan(selected_sem_id[0])
            refresh_sem()
        except (AppError, mysql.connector.Error) as err:
            error_box("Semester", err)

    def hapus_sem():
        if selected_sem_id[0] is None:
            messagebox.showwarning("Semester", "Pilih semester terlebih dahulu.", parent=halaman)
            return
        if not messagebox.askyesno("Hapus Semester", "Hapus semester yang dipilih?", parent=halaman):
            return
        try:
            semester.hapus(selected_sem_id[0])
            refresh_sem()
            clear_sem()
        except (AppError, mysql.connector.Error) as err:
            error_box("Semester", err)

    ttk.Button(sem_buttons, text="Tambah", command=simpan_sem).pack(fill="x", pady=3)
    ttk.Button(sem_buttons, text="Aktifkan", command=aktifkan_sem).pack(fill="x", pady=3)
    ttk.Button(sem_buttons, text="Baru", command=clear_sem).pack(fill="x", pady=3)
    ttk.Button(sem_buttons, text="Hapus", command=hapus_sem).pack(fill="x", pady=3)
    sem_tree.bind("<<TreeviewSelect>>", pilih_sem)

    # =========================================================
    # INITIAL LOAD
    # =========================================================
    refresh_jurusan()
    refresh_prodi()
    refresh_kur_prodi_combo()
    refresh_kur()
    refresh_mk_kur_combo()
    refresh_mk()
    refresh_sem()

    return halaman
