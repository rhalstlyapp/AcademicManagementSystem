# Academic Management System (SIAKAD)

**Academic Management System (SIAKAD)** adalah aplikasi desktop berbasis **Python** dan **MySQL** dengan antarmuka grafis menggunakan **Tkinter/ttk** untuk mengelola data akademik, mahasiswa, dosen, perkuliahan, nilai, IPS/IPK, transkrip, dan agenda tugas mahasiswa.

Project ini dikembangkan untuk keperluan pembelajaran dan tugas akademik.

---

## Tentang Project

Academic Management System dirancang untuk membantu pengelolaan data akademik secara terstruktur melalui aplikasi GUI yang memisahkan lapisan tampilan, logika aplikasi, utilitas, dan basis data.

Sistem memiliki **tiga role utama**:

- **Admin** — mengelola data master akademik, mahasiswa, dosen, kelas, semester, serta data nilai.
- **Dosen** — mengakses data mahasiswa sesuai program studinya dan menginput nilai.
- **Mahasiswa** — melihat profil, nilai, IPS, IPK, transkrip, serta agenda tugas sendiri.

> **Catatan:** Fitur **KRS (Kartu Rencana Studi)** sudah dihapus dari project. Database tidak lagi menggunakan tabel `krs` atau `krs_detail`.

---

## Fitur Utama

### Autentikasi & Hak Akses

- Login pengguna berbasis akun.
- Kontrol akses berbasis role (**Admin**, **Dosen**, dan **Mahasiswa**).
- Penyimpanan password aman menggunakan *hashing* (`bcrypt`).
- Manajemen *session* pengguna untuk mengatur navigasi dan hak akses halaman.

### Fitur Admin

- Mengelola data **Jurusan** dan **Program Studi**.
- Mengelola **Kurikulum** dan **Mata Kuliah**.
- Mengelola **Semester Akademik**.
- Mengelola **Kelas** dan dosen pengajar.
- Mengelola **Mahasiswa** dan **Dosen**.
- Mengelola **Data Nilai** mahasiswa.

### Fitur Mahasiswa

- Melihat informasi profil dan status akademik.
- Melihat daftar nilai per mata kuliah.
- Melihat **IPS** (Indeks Prestasi Semester).
- Melihat **IPK** (Indeks Prestasi Kumulatif).
- Melihat **Transkrip Akademik**.

### Pengelolaan Nilai

Nilai akademik disimpan pada tabel `nilai_mahasiswa` dan terhubung langsung dengan mahasiswa, mata kuliah, serta semester akademik. Sistem menyediakan nilai akhir/skala nilai serta perhitungan IPS, IPK, dan transkrip.

**Tidak ada lagi alur nilai melalui KRS.**

---

## Arsitektur Database

Database menggunakan **MySQL** dengan desain relasional serta penerapan berbagai aturan integritas data:

- **Primary Key** & **Foreign Key**
- **Unique Constraint** & **Check Constraint**
- **View**

### Tabel Utama

| Tabel | Fungsi |
| :--- | :--- |
| `roles` | Menyimpan role pengguna |
| `users` | Menyimpan akun pengguna |
| `admin` | Menyimpan profil admin |
| `jurusan` | Menyimpan data jurusan |
| `program_studi` | Menyimpan program studi |
| `dosen` | Menyimpan data dosen |
| `mahasiswa` | Menyimpan data mahasiswa |
| `kurikulum` | Menyimpan kurikulum per program studi |
| `mata_kuliah` | Menyimpan data mata kuliah |
| `prasyarat_mk` | Menyimpan relasi prasyarat mata kuliah |
| `semester_akademik` | Menyimpan periode semester akademik |
| `kelas` | Menyimpan kelas mata kuliah |
| `kelas_dosen` | Menghubungkan kelas dengan dosen pengajar |
| `nilai_mahasiswa` | Menyimpan nilai mahasiswa |
| `ip_semester` | Menyimpan hasil perhitungan IPS |
| `tugas_mahasiswa` | Menyimpan agenda tugas pribadi mahasiswa |
| `pengajuan_perubahan_nim` | Menyimpan pengajuan perubahan NIM |

---

# Struktur Project

```text
AcademicManagementSystem/
├── assets/
│   ├── colors.py
│   └── styles.py
│
├── backend/
│   ├── auth.py
│   ├── dashboard.py
│   ├── dosen.py
│   ├── ipk.py
│   ├── jurusan.py
│   ├── kelas.py
│   ├── prodi.py
│   ├── mahasiswa.py
│   ├── mata_kuliah.py
│   ├── profile.py
│   ├── semester.py
│   ├── nilai.py
│   ├── skala_nilai.py
│   └── tugas.py
│
├── database/
│   ├── connection.py
│   ├── create_admin.py
│   ├── create_tugas_mahasiswa.sql
│   ├── migrate_fakultas_to_jurusan.sql
│   ├── migrate_student_public_registration.sql
│   ├── schema.sql
│   ├── seed.sql
│   ├── triggers_views.sql
│   └── seed_jurusan_prodi.sql
│
├── docs/
│   └── erd_ipk.png
│
├── frontend/
│   ├── dosen.py
│   ├── dosen_page.py
│   ├── main_window.py
│   ├── login_page.py
│   ├── mahasiswa_page.py
│   ├── profile_page.py
│   ├── akademik_master_page.py
│   ├── nilai_page.py
│   ├── tugas_page.py
│   └── transkrip_page.py
│
├── utils/
│   ├── recent_accounts.py
│   ├── validators.py
│   ├── security.py
│   ├── session.py
│   └── permissions.py
│
├── .env.example
├── .gitignore
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

### Pembagian Layer

| Folder | Tanggung Jawab |
| :--- | :--- |
| `frontend/` | Antarmuka pengguna / GUI aplikasi menggunakan Tkinter/ttk |
| `backend/` | Logika bisnis dan operasi query ke database |
| `database/` | Koneksi database, skema tabel, seed data, view dan script pembuatan akun admin |
| `utils/` | Modul pendukung seperti validasi input, keamanan, manajemen session, dan permission |
| `assets/` | Aset visual atau resource pendukung tampilan aplikasi |
| `docs/` | Dokumentasi project, termasuk diagram ERD |

---

## Teknologi yang Digunakan

- **Python**
- **Tkinter / ttk**
- **MySQL 8.0+**
- **mysql-connector-python**
- **bcrypt**
- **python-dotenv**
- **Pillow**

Daftar lengkap dependency tersedia pada berkas `requirements.txt`.

---

## Instalasi & Menjalankan Aplikasi

### 1. Clone Repository

```bash
git clone https://github.com/rhalstlyapp/AcademicManagementSystem.git
cd AcademicManagementSystem
```

### 2. Buat & Aktifkan Virtual Environment

Buat virtual environment:

```bash
python -m venv venv
```

Aktifkan pada Windows:

```bash
venv\Scripts\activate
```

Install seluruh dependency:

```bash
pip install -r requirements.txt
```

### 3. Setup Database MySQL

Pastikan layanan MySQL sudah berjalan, lalu jalankan file SQL di folder `database/` sesuai urutan berikut:

1. `schema.sql` — membuat struktur tabel dan constraint dari awal.
2. `seed.sql` — mengisi data awal.
3. `triggers_views.sql` — menyiapkan view dan logika database yang diperlukan aplikasi.

### 4. Konfigurasi Environment

Salin berkas `.env.example` menjadi `.env`, lalu sesuaikan kredensial database lokal:

```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=siakad
DB_USER=root
DB_PASSWORD=
```

> **Catatan:** Jangan mengunggah berkas `.env` ke repository publik.

### 5. Membuat Akun Admin

Setelah database siap, jalankan:

```bash
python database/create_admin.py
```

Password admin akan diminta secara interaktif saat script dijalankan dan tidak disimpan secara *hardcoded* di dalam kode sumber.

Akun mahasiswa dapat dibuat sesuai alur yang tersedia pada aplikasi.

### 6. Menjalankan Aplikasi

```bash
python main.py
```

Aplikasi akan menampilkan halaman login terlebih dahulu sebelum mengarahkan pengguna sesuai role.

---

## Alur Sistem

```text
                ┌──────────────┐
                │    Login     │
                └──────┬───────┘
                       │
              ┌────────┴────────┐
              │                 │
              ▼                 ▼
          Admin             Mahasiswa
              │                 │
              ▼                 ▼
       Kelola Data         Lihat Data
       Akademik            Akademik
              │                 │
              ▼                 ▼
        Input Nilai        Nilai / IPK
              │
              ▼
        Database MySQL
              │
              ▼
        Database MySQL
```

---

## Dokumentasi & ERD

Diagram relasi entitas (**ERD**) berikut menggambarkan struktur database SIAKAD **setelah fitur KRS dihapus**. Diagram ini mengikuti relasi yang didefinisikan pada `database/schema.sql`.

> **Catatan:** Sistem tidak lagi memiliki tabel `krs` atau `krs_detail`. Nilai mahasiswa tersimpan langsung pada `nilai_mahasiswa` dan terhubung ke mahasiswa, mata kuliah, dan semester akademik.

```mermaid
erDiagram
    ROLES ||--o{ USERS : memiliki
    USERS ||--o| ADMIN : memiliki
    USERS ||--o| DOSEN : memiliki
    USERS ||--o| MAHASISWA : memiliki

    JURUSAN ||--o{ PROGRAM_STUDI : memiliki
    PROGRAM_STUDI ||--o{ DOSEN : memiliki
    PROGRAM_STUDI ||--o{ MAHASISWA : memiliki
    DOSEN ||--o{ MAHASISWA : "dosen PA"

    PROGRAM_STUDI ||--o{ KURIKULUM : memiliki
    KURIKULUM ||--o{ MATA_KULIAH : memiliki

    MATA_KULIAH ||--o{ PRASYARAT_MK : memiliki
    MATA_KULIAH ||--o{ PRASYARAT_MK : prasyarat

    MATA_KULIAH ||--o{ KELAS : memiliki
    SEMESTER_AKADEMIK ||--o{ KELAS : memiliki
    KELAS ||--o{ KELAS_DOSEN : memiliki
    DOSEN ||--o{ KELAS_DOSEN : mengajar

    MAHASISWA ||--o{ NILAI_MAHASISWA : memiliki
    MATA_KULIAH ||--o{ NILAI_MAHASISWA : dinilai
    SEMESTER_AKADEMIK ||--o{ NILAI_MAHASISWA : "pada semester"
    DOSEN ||--o{ NILAI_MAHASISWA : menginput

    MAHASISWA ||--o{ IP_SEMESTER : memiliki
    SEMESTER_AKADEMIK ||--o{ IP_SEMESTER : menghitung

    MAHASISWA ||--o{ TUGAS_MAHASISWA : memiliki
    MAHASISWA ||--o{ PENGAJUAN_PERUBAHAN_NIM : mengajukan
    USERS ||--o{ PENGAJUAN_PERUBAHAN_NIM : memproses
```

### Entitas Utama

- **Users & Roles:** `roles`, `users`, `admin`
- **Struktur akademik:** `jurusan`, `program_studi`, `kurikulum`, `mata_kuliah`, `prasyarat_mk`
- **Perkuliahan:** `semester_akademik`, `kelas`, `kelas_dosen`
- **Nilai akademik:** `nilai_mahasiswa`, `ip_semester`
- **Mahasiswa:** `mahasiswa`, `tugas_mahasiswa`, `pengajuan_perubahan_nim`

**File ERD:** `docs/erd_ipk.png`

> Jika gambar ERD di folder `docs/` diperbarui, pastikan struktur dan relasinya tetap mengikuti `database/schema.sql`.

## Keamanan

Project menerapkan beberapa mekanisme keamanan, antara lain:

- Hashing password menggunakan **bcrypt**.
- Pembatasan akses fitur berdasarkan **role** dan **session**.
- Pengelolaan konfigurasi sensitif melalui environment variables (`.env`).
- Pemisahan antara layer `frontend`, `backend`, `database`, dan `utils`.
- Validasi data pada sisi aplikasi maupun database.

---

## Panduan Kontribusi & Git Workflow

Project dikembangkan secara kolaboratif melalui GitHub dengan branch utama:

```text
main
```

Gunakan branch terpisah untuk pengembangan fitur atau perbaikan bug sebelum melakukan merge ke `main`.

Contoh nama branch:

```text
feature/login
feature/nilai
feature/ipk
fix/register
fix/database
```

Contoh format pesan commit:

```text
feat: menambahkan fitur login
fix: memperbaiki validasi register
docs: memperbarui README
refactor: merapikan backend
```

---

## Status & Lisensi

**Status:** Tahap finalisasi project. Dokumentasi diarahkan agar tetap sinkron dengan frontend, backend, dan database yang digunakan saat ini.

**KRS:** Sudah dihapus dari frontend, backend, dan schema database.

**Lisensi:** Untuk keperluan pembelajaran dan tugas akademik.
