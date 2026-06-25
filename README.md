# University Presence - Desktop Application

A clean, modern, and high-performance desktop application for **University Presence (Attendance) Tracking** with multi-role access control (Dosen / Lecturer & Mahasiswa / Student). Built with **Python (Tkinter)**, backed by **PostgreSQL**, managed with **uv**, and organized using the **MVC (Model-View-Controller) + Repository Pattern**.

---

## 📌 Biodata Mahasiswa (SOP)
* **Nama Lengkap:** Xenza Developer
* **Nomor Induk Mahasiswa (NIM):** 220010100
* **Mata Kuliah:** Pemrograman Aplikasi Desktop
* **Pola Proyek (VCS):** Repository Pattern = MVC (GitHub / branch: `main`)
* **Database Platform:** PostgreSQL

---

## ✨ Fitur Utama
1. **Otentikasi & Keamanan (Bcrypt Hashing):**
   * Pengecekan login terenkripsi menggunakan algoritma `bcrypt` untuk melindungi password user di database.
   * Toggle tampilkan/sembunyikan password pada form login.
2. **Otorisasi Peran Terpisah (Role-based Views):**
   * **Dashboard Dosen:**
     * Statistik kehadiran mahasiswa dengan **Grafik Visual Interaktif** (digambar manual di Tkinter Canvas).
     * Sesi Presensi Instan: Menghasilkan kode acak **6-Digit OTP** berdurasi waktu yang ditentukan dengan sisa waktu dihitung mundur secara real-time.
     * Pengelolaan Kehadiran: Mengubah status kehadiran mahasiswa secara manual (Hadir, Sakit, Izin, Alpa).
     * Manajemen Perizinan: Menyetujui/menolak pengajuan permohonan izin/sakit mahasiswa.
   * **Dashboard Mahasiswa:**
     * Ringkasan log persentase kehadiran perkuliahan.
     * Pengisian presensi OTP dengan **Verifikasi Geofencing Lokasi GPS Palsu** (animasi radar penyapuan satelit visual).
     * Form pengajuan permohonan izin atau sakit langsung ke dosen pengampu kelas beserta riwayat status persetujuannya.
3. **Biodata Pengembang Internal:** Halaman informasi profil pembuat aplikasi yang terintegrasi secara visual.

---

## 🛠️ Tech Stack & Dependencies
* **Core:** Python 3.10+
* **Framework GUI:** Tkinter & ttk
* **Database Driver:** `psycopg[binary]` (PostgreSQL adapter)
* **Keamanan:** `bcrypt`
* **Konfigurasi:** `python-dotenv`
* **Package Manager:** `uv` (Fast Python packaging)

---

## 📂 Struktur Proyek (MVC Pattern)
```
university-presence/
├── pyproject.toml         # Metadata & Dependensi proyek (uv)
├── compose.yaml           # Docker Compose untuk database PostgreSQL lokal
├── .env                   # Kredensial & variabel lingkungan koneksi DB
├── schema.sql             # Defenisi Tabel & Seeding data uji coba awal
├── main.py                # Entrypoint inisialisasi & startup aplikasi
├── README.md              # Dokumentasi SOP
├── model/
│   ├── __init__.py
│   ├── database.py        # Pengelola pool koneksi PostgreSQL
│   ├── entities.py        # Representasi entitas data (Dataclasses)
│   └── repositories.py    # Logika query database (Repository Pattern)
├── controller/
│   ├── __init__.py
│   ├── auth_controller.py # Validasi login & enkripsi password
│   ├── lecturer_controller.py
│   └── student_controller.py
└── view/
    ├── __init__.py
    ├── styles.py          # Token visual, palet warna, & helper widget
    ├── main_window.py     # Root frame & View transitions router
    ├── login_view.py      # Tampilan Login Form
    ├── lecturer_view.py   # Halaman Dashboard Dosen & Canvas Chart
    ├── student_view.py    # Halaman Dashboard Mahasiswa & Radar GPS
    └── biodata_view.py    # Tampilan Biodata Penulis (SOP)
```

---

## 🚀 Panduan Instalasi & Menjalankan Aplikasi

### Prerequisites
* Pastikan Anda memiliki **Docker** dan **Docker Compose** terinstal jika ingin menjalankan database PostgreSQL secara otomatis.
* Pastikan **uv** sudah terpasang. Jika belum, pasang menggunakan command:
  ```bash
  curl -sSf https://rye.astral.sh/uv/install.sh | sh
  ```

### Langkah-langkah Memulai
1. **Clone & Masuk ke Folder Proyek:**
   ```bash
   cd university-presence
   ```

2. **Jalankan Database PostgreSQL (Docker Compose):**
   Gunakan file compose untuk menyalakan PostgreSQL di port `5432`:
   ```bash
   docker compose up -d
   ```
   *Database akan otomatis terbuat dengan nama `university_presence`.*

3. **Inisialisasi Project Environment & Jalankan Aplikasi:**
   Gunakan `uv` untuk menginstal dependensi secara otomatis dan menjalankan file `main.py`:
   ```bash
   uv run main.py
   ```
   *Catatan: Saat pertama kali dijalankan, sistem akan mendeteksi tabel kosong dan otomatis melakukan migrasi struktur tabel serta menyemai data uji coba (seeding) dari file `schema.sql`.*

---

## 🔑 Data Uji Coba Kredensial Login (Pre-seeded)

Semua akun menggunakan password bawaan: `password123`.

| Username | Role | NIP / NIM | Kegunaan Uji Coba |
|---|---|---|---|
| `dosen1` | Dosen | `198503152012121002` | Membuat sesi presensi OTP, menyetujui izin, & cek rekap kelas |
| `mahasiswa1` | Mahasiswa | `220010101` | Input presensi OTP, kirim permohonan surat izin sakit |
| `mahasiswa2` | Mahasiswa | `220010102` | Akun mahasiswa pendukung data statistik kehadiran |

---

## 📝 Alur Pengujian Fitur Aplikasi
1. Login menggunakan akun Dosen (`dosen1`).
2. Masuk ke tab **Buat Sesi**, pilih kelas (misal: *Desktop Programming*), tentukan durasi (misal: *10 menit*), lalu klik **Generate Kode OTP**. Catat 6-digit kode OTP yang muncul.
3. Logout, lalu login kembali sebagai Mahasiswa (`mahasiswa1`).
4. Buka tab **Pengajuan Izin**, kirim pengajuan surat sakit untuk mata kuliah *Desktop Programming* dengan alasan tertentu.
5. Pindah ke tab **Presensi OTP**, masukkan kode 6-digit OTP yang didapatkan dari dosen sebelumnya. Klik **Submit Presensi**. Anda akan melihat animasi radar pencarian satelit lokasi GPS berjalan selama beberapa detik sebelum konfirmasi presensi berhasil disimpan.
6. Logout, dan login kembali sebagai Dosen (`dosen1`).
7. Buka tab **Persetujuan Izin**, Anda akan melihat surat sakit dari `mahasiswa1`. Klik **Setujui Izin**.
8. Buka tab **Dashboard** dosen, Anda akan melihat diagram visual grafik persentase kehadiran kelas terupdate secara dinamis (warna biru tua indigo).
9. Buka tab **Biodata** untuk melihat profil pengembang/mahasiswa.

---

## 📸 Screenshots Hasil Pengujian
*Silakan ambil tangkap layar (screenshot) aplikasi Anda saat berjalan dan tempatkan berkas gambarnya di direktori proyek Anda (misalnya dalam folder bernama `screenshots/` dengan nama berkas berikut), agar muncul secara visual di halaman repositori GitHub Anda:*

### 1. Halaman Login
*Menampilkan antarmuka masuk, validasi form, dan opsi tampilkan kata sandi.*
![Halaman Login](screenshots/login.png)

### 2. Dashboard Dosen
*Menampilkan sambutan, nama dosen, NIP, peran (Role: Dosen), grafik visual kehadiran kelas, generator OTP, dan tombol logout.*
![Dashboard Dosen](screenshots/dashboard_dosen.png)

### 3. Dashboard Mahasiswa
*Menampilkan sambutan, nama mahasiswa, NIM, peran (Role: Mahasiswa), diagram ringkasan status kehadiran, radar animasi validasi lokasi GPS, form pengajuan surat sakit/izin, dan tombol logout.*
![Dashboard Mahasiswa](screenshots/dashboard_mahasiswa.png)

