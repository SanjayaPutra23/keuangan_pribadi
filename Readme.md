# Sistem Manajemen Keuangan Pribadi (Personal Finance Manager)

Aplikasi web berbasis **Python (Flask)** dan **MySQL** yang dirancang untuk membantu pengguna mengelola keuangan pribadi secara profesional, terstruktur, dan modern. Proyek ini dibuat untuk memenuhi **Tugas Akhir mata kuliah Basis Data**.

---

## 🌟 Fitur Utama

Aplikasi ini memiliki fitur lengkap layaknya aplikasi keuangan profesional (**"Super App"**):

### 1️⃣ 📊 Dashboard Interaktif

* **Ringkasan Keuangan**: Total Pemasukan, Pengeluaran, Saldo, dan Jumlah Transaksi.
* **Visualisasi Data**:

  * Grafik Garis (Arus Kas Bulanan)
  * 3 Grafik Donat (Kategori, Komposisi Tabungan, Status Hutang)
* **Financial Health Check**: Analisis otomatis kesehatan finansial (Rapor A–F) berdasarkan rasio tabungan.
* **Gamifikasi**: Sistem medali/badges (Si Rajin Catat, Anti Boros, Sultan, dll).
* **Mode Privasi**: Sensor saldo (ikon mata).
* **Tips Harian**: Kutipan/tips keuangan acak setiap refresh.

---

### 2️⃣ 💸 Manajemen Transaksi (Recording)

* **CRUD Lengkap**: Tambah, Edit, Hapus transaksi.
* **Filter Canggih**: Rentang tanggal & pencarian keyword.

#### 📄 Laporan Profesional

* **Cetak PDF**: Format laporan resmi dengan KOP.
* **Export Excel (.csv)**: Unduh riwayat transaksi.

---

### 3️⃣ 🎯 Perencanaan & Pengendalian (Controlling)

* **Budgeting (Anggaran)**: Batas maksimal pengeluaran per kategori.
* **Indikator Warna**:

  * 🟢 Hijau (Aman)
  * 🟡 Kuning (>75%)
  * 🔴 Merah (Over Budget)
* **Savings Goals (Tabungan)**: Target impian + progress bar.
* **Subscription Tracker**: Pantau tagihan rutin & estimasi total beban bulanan.

---

### 4️⃣ 📒 Manajemen Hutang (Debt Manager)

* Catat **Hutang** dan **Piutang**.
* Sistem cicilan otomatis update status menjadi **LUNAS**.
* Visualisasi progress sisa tagihan.

---

### 5️⃣ 🛠️ Utilitas & Keamanan

* **Kalkulator Mimpi**: Simulasi menabung.
* **Backup & Restore**: Simpan & pulihkan data (JSON).
* **Profil Akun**: Ganti username, password, upload foto.
* **Kalender Keuangan**: Tampilan transaksi berbasis kalender.

---

## 🛠️ Teknologi yang Digunakan

* **Backend**: Python (Flask Microframework)
* **Database**: MySQL
* **Frontend**: HTML5, CSS3, Bootstrap 5
* **Visualisasi**: Chart.js, FullCalendar.js
* **Assets**: FontAwesome

---

## ⚙️ Cara Instalasi & Menjalankan

### 1️⃣ Persiapan Database

1. Jalankan XAMPP / Laragon.
2. Buat database bernama:

   ```sql
   keuangan_pribadi_db
   ```
3. Import file SQL (ada pilihan di folder khusus untuk XAMPP dan Laragon).

---

### 2️⃣ Instalasi Python & Library

Buka terminal di folder project:

Install dependency:

```bash
pip install Flask mysql-connector-python werkzeug
```

---

### 3️⃣ Konfigurasi Database

Edit `config.py`:

```python
class Config:
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = ''
    MYSQL_DB = 'keuangan_pribadi_db'
    MYSQL_PORT = 3307 -> #jangan lupa diganti port nya sesuai port anda
```

Edit `app.py` cari dibagian:

```python
def get_db_connection():
    conn = mysql.connector.connect(
        host=app.config["MYSQL_HOST"],
        port=app.config.get("MYSQL_PORT", 3307), -> ganti port sesuai port anda
        user=app.config["MYSQL_USER"],
        password=app.config["MYSQL_PASSWORD"],
        database=app.config["MYSQL_DB"],
    )
    return conn
```

---

### 4️⃣ Setup Admin Pertama Kali

Jalankan aplikasi:

```bash
python app.py
```

Login:

```
Username: Sanjaya
Password: 230511039
```

---

## 📂 Struktur Database (ERD Sederhana)

* **users** → Data login & foto profil
* **kategori** → Jenis kategori
* **transaksi** → Riwayat pemasukan/pengeluaran
* **budget** → Limit anggaran per kategori
* **goals** → Target tabungan
* **debts** → Data hutang/piutang
* **subscriptions** → Data langganan rutin

---

## 📸 Tampilan Aplikasi

* Desain **Clean, Modern, Responsive**
* Sidebar navigasi collapsible
* Card dengan efek gradient
* Flash message interaktif

---

## 📝 Catatan Pengembang

* Dikembangkan untuk tujuan edukasi.
* Password di-hash menggunakan `werkzeug.security`.
* Pastikan folder `static/uploads` dibuat manual.

---

© 2026 Sistem Manajemen Keuangan Pribadi
