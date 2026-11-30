"""Halaman nilai mahasiswa dan input nilai berbasis komponen."""

import tkinter as tk
from tkinter import messagebox, ttk

import mysql.connector

from assets.colors import BG_COLOR, TEXT_DARK
from backend import mahasiswa, nilai
from utils.validators import AppError


def tampilkan_nilai(parent, user):
    for widget in parent.winfo_children():
        widget.destroy()

    tk.Label(
        parent,
        text="Nilai Mahasiswa",
        font=("Segoe UI", 20, "bold"),
        bg=BG_COLOR,
        fg=TEXT_DARK,
    ).pack(anchor="w", pady=(0, 12))

    selected_id = user.get("mahasiswa_id")
    if user["role"] in ("admin", "dosen"):
        try:
            students = mahasiswa.daftar()
        except (AppError, mysql.connector.Error) as err:
            messagebox.showerror("Data mahasiswa", str(err), parent=parent)
            return
        if not students:
            tk.Label(parent, text="Belum ada mahasiswa.", bg=BG_COLOR).pack(anchor="w")
            return

        choices = ttk.Combobox(
            parent,
            state="readonly",
            width=55,
            values=[f"{row['nim']} - {row['nama_lengkap']}" for row in students],
        )
        choices.pack(anchor="w", pady=(0, 12))
        choices.current(0)
        ids = [row["mahasiswa_id"] for row in students]
    else:
        choices = None
        ids = []

    cols = ("semester", "kode", "mata_kuliah", "sks", "angka", "huruf", "status")
    table = ttk.Treeview(parent, columns=cols, show="headings", height=18)
    for col, label, width in (
        ("semester", "Semester", 100),
        ("kode", "Kode", 95),
        ("mata_kuliah", "Mata Kuliah", 260),
        ("sks", "SKS", 55),
        ("angka", "Nilai Akhir", 90),
        ("huruf", "Huruf", 65),
        ("status", "Status", 120),
    ):
        table.heading(col, text=label)
        table.column(col, width=width, anchor="w")
    table.pack(fill="both", expand=True)

    def muat(event=None):
        target_id = selected_id
        if choices is not None:
            index = choices.current()
            if index < 0:
                return
            target_id = ids[index]

        for item in table.get_children():
            table.delete(item)

        try:
            rows = nilai.daftar(target_id)
        except AppError as err:
            messagebox.showerror("Nilai", str(err), parent=parent)
            return
        except mysql.connector.Error as err:
            messagebox.showerror("Database", str(err), parent=parent)
            return

        for row in rows:
            table.insert(
                "",
                "end",
                values=(
                    row["kode_semester"],
                    row["kode_mk"],
                    row["nama_mk"],
                    row["sks"],
                    row["nilai_akhir"],
                    row["huruf_mutu"],
                    row["status_kelulusan"],
                ),
            )

    def buka_rincian():
        item = table.focus()
        if not item:
            messagebox.showwarning(
                "Rincian Nilai",
                "Pilih nilai terlebih dahulu.",
                parent=parent,
            )
            return

        values = table.item(item, "values")
        target_id = selected_id
        if choices is not None:
            index = choices.current()
            if index < 0:
                return
            target_id = ids[index]

        try:
            rows = nilai.rincian_nilai_by_kode(
                target_id,
                values[1],
                values[0],
            )
        except (AppError, mysql.connector.Error) as err:
            messagebox.showerror("Rincian Nilai", str(err), parent=parent)
            return

        if not rows:
            messagebox.showinfo(
                "Rincian Nilai",
                "Belum ada rincian komponen untuk nilai ini.",
                parent=parent,
            )
            return

        dialog = tk.Toplevel(parent.winfo_toplevel())
        dialog.title("Rincian Nilai")
        dialog.transient(parent.winfo_toplevel())
        dialog.grab_set()

        frame = ttk.Frame(dialog, padding=18)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame,
            text=f"{values[1]} - {values[2]}",
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w")
        ttk.Label(
            frame,
            text=f"Semester {values[0]} | SKS {values[3]}",
        ).pack(anchor="w", pady=(2, 12))

        detail = ttk.Treeview(
            frame,
            columns=("komponen", "bobot", "nilai", "kontribusi"),
            show="headings",
            height=6,
        )
        for col, title, width in (
            ("komponen", "Komponen", 150),
            ("bobot", "Bobot", 80),
            ("nilai", "Nilai", 80),
            ("kontribusi", "Kontribusi", 100),
        ):
            detail.heading(col, text=title)
            detail.column(col, width=width, anchor="center")
        detail.pack(fill="x")

        for row in rows:
            detail.insert(
                "",
                "end",
                values=(
                    row["nama_komponen"],
                    f"{row['bobot']}%",
                    row["nilai"],
                    row["kontribusi"],
                ),
            )

        ttk.Label(
            frame,
            text=f"Nilai akhir: {values[4]}  |  Huruf: {values[5]}",
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="e", pady=(12, 0))

        ttk.Button(frame, text="Tutup", command=dialog.destroy).pack(
            anchor="e", pady=(12, 0)
        )

    ttk.Button(parent, text="Muat Nilai", command=muat).pack(anchor="w", pady=(8, 0))
    ttk.Button(
        parent,
        text="Lihat Rincian Nilai",
        command=buka_rincian,
    ).pack(anchor="w", pady=(6, 0))

    if choices is not None:
        choices.bind("<<ComboboxSelected>>", muat)

    if user["role"] == "dosen":
        def buka_input_nilai():
            try:
                students = nilai.mahasiswa_untuk_input()
                semesters = nilai.semester_untuk_input()
            except (AppError, mysql.connector.Error) as err:
                messagebox.showerror("Input Nilai", str(err), parent=parent)
                return

            if not students:
                messagebox.showinfo(
                    "Input Nilai",
                    "Belum ada mahasiswa aktif pada program studi Anda.",
                    parent=parent,
                )
                return
            if not semesters:
                messagebox.showinfo(
                    "Input Nilai",
                    "Data semester belum tersedia.",
                    parent=parent,
                )
                return

            dialog = tk.Toplevel(parent.winfo_toplevel())
            dialog.title("Input Rincian Nilai")
            dialog.transient(parent.winfo_toplevel())
            dialog.grab_set()

            form = ttk.Frame(dialog, padding=18)
            form.pack(fill="both", expand=True)

            ttk.Label(form, text="Mahasiswa").pack(anchor="w")
            student_choice = ttk.Combobox(
                form,
                state="readonly",
                width=56,
                values=[
                    f"{row['nim']} - {row['nama_lengkap']}" for row in students
                ],
            )
            student_choice.pack(fill="x", pady=(4, 10))
            student_choice.current(0)

            ttk.Label(form, text="Mata kuliah").pack(anchor="w")
            course_choice = ttk.Combobox(form, state="readonly", width=56)
            course_choice.pack(fill="x", pady=(4, 10))
            course_rows = []

            ttk.Label(form, text="Semester").pack(anchor="w")
            semester_choice = ttk.Combobox(
                form,
                state="readonly",
                width=56,
                values=[
                    f"{row['kode_semester']} - {row['tahun_akademik']}"
                    for row in semesters
                ],
            )
            semester_choice.pack(fill="x", pady=(4, 10))
            semester_choice.current(0)

            pesan_course = ttk.Label(form, text="")
            pesan_course.pack(anchor="w", pady=(0, 8))

            component_frame = ttk.LabelFrame(
                form,
                text="Komponen Penilaian",
                padding=10,
            )
            component_frame.pack(fill="x", pady=(2, 8))

            component_vars = []

            preview = ttk.Label(form, text="Nilai akhir: -")
            preview.pack(anchor="w", pady=(4, 8))

            def muat_komponen():
                component_vars.clear()
                for child in component_frame.winfo_children():
                    child.destroy()

                if course_choice.current() < 0:
                    return

                course = course_rows[course_choice.current()]
                try:
                    components = nilai.komponen_untuk_mk(course["mk_id"])
                except (AppError, mysql.connector.Error) as err:
                    pesan_course.configure(text=str(err))
                    return

                total_bobot = sum(float(c["bobot"]) for c in components)
                pesan_course.configure(
                    text=f"Total bobot: {total_bobot:.2f}%"
                )

                for row, component in enumerate(components):
                    ttk.Label(
                        component_frame,
                        text=f"{component['nama_komponen']} ({component['bobot']}%)",
                        width=28,
                    ).grid(row=row, column=0, sticky="w", pady=4)

                    var = tk.StringVar()
                    ttk.Entry(
                        component_frame,
                        textvariable=var,
                        width=15,
                    ).grid(
                        row=row,
                        column=1,
                        sticky="w",
                        padx=(12, 0),
                        pady=4,
                    )
                    component_vars.append((component, var))

            def muat_mata_kuliah(event=None):
                nonlocal course_rows
                course_choice.set("")
                course_rows = []

                try:
                    course_rows = nilai.mata_kuliah_untuk_input(
                        students[student_choice.current()]["mahasiswa_id"],
                    )
                except (AppError, mysql.connector.Error) as err:
                    pesan_course.configure(text=str(err))
                    return

                course_choice["values"] = [
                    f"{row['kode_mk']} - {row['nama_mk']} ({row['sks']} SKS)"
                    for row in course_rows
                ]

                if course_rows:
                    course_choice.current(0)
                    muat_komponen()
                else:
                    pesan_course.configure(
                        text="Mata kuliah aktif untuk program studi ini belum tersedia."
                    )

            def preview_score():
                if course_choice.current() < 0 or semester_choice.current() < 0:
                    messagebox.showwarning(
                        "Input Nilai",
                        "Pilih mata kuliah dan semester terlebih dahulu.",
                        parent=dialog,
                    )
                    return

                scores = {
                    component["komponen_id"]: var.get()
                    for component, var in component_vars
                }

                try:
                    result = nilai.pratinjau(
                        {
                            "mk_id": course_rows[course_choice.current()]["mk_id"],
                            "scores": scores,
                        }
                    )
                except (AppError, mysql.connector.Error) as err:
                    messagebox.showerror(
                        "Pratinjau nilai",
                        str(err),
                        parent=dialog,
                    )
                    return

                rincian_text = " | ".join(
                    f"{row['nama_komponen']}: {row['kontribusi']}"
                    for row in result["rincian"]
                )
                preview.configure(
                    text=(
                        f"Nilai akhir: {result['nilai_akhir']}  |  "
                        f"Huruf: {result['huruf_mutu']}  |  "
                        f"Bobot: {result['bobot_mutu']}\n"
                        f"Kontribusi: {rincian_text}"
                    )
                )

            def save_score():
                if course_choice.current() < 0 or semester_choice.current() < 0:
                    messagebox.showwarning(
                        "Input Nilai",
                        "Pilih mata kuliah dan semester terlebih dahulu.",
                        parent=dialog,
                    )
                    return

                student = students[student_choice.current()]
                course = course_rows[course_choice.current()]
                semester = semesters[semester_choice.current()]
                scores = {
                    component["komponen_id"]: var.get()
                    for component, var in component_vars
                }

                try:
                    result = nilai.simpan(
                        student["mahasiswa_id"],
                        course["mk_id"],
                        semester["semester_id"],
                        {"scores": scores},
                    )
                except (AppError, mysql.connector.Error) as err:
                    messagebox.showerror(
                        "Simpan nilai",
                        str(err),
                        parent=dialog,
                    )
                    return

                messagebox.showinfo(
                    "Nilai Berhasil",
                    f"Nilai akhir {result['nilai_akhir']} ({result['huruf_mutu']}) "
                    "berhasil difinalisasi.",
                    parent=dialog,
                )

                target_student_id = student["mahasiswa_id"]
                if choices is not None and target_student_id in ids:
                    choices.current(ids.index(target_student_id))

                dialog.destroy()
                muat()

            button_row = ttk.Frame(form)
            button_row.pack(fill="x", pady=(8, 0))
            ttk.Button(
                button_row,
                text="Pratinjau Nilai Akhir",
                command=preview_score,
            ).pack(side="left")
            ttk.Button(
                button_row,
                text="Finalisasi Nilai",
                command=save_score,
            ).pack(side="right")

            student_choice.bind(
                "<<ComboboxSelected>>",
                muat_mata_kuliah,
            )
            course_choice.bind(
                "<<ComboboxSelected>>",
                lambda event: muat_komponen(),
            )
            muat_mata_kuliah()

        ttk.Button(
            parent,
            text="Input Nilai",
            command=buka_input_nilai,
        ).pack(anchor="w", pady=(8, 0))

    muat()
