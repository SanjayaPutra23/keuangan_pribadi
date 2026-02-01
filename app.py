import random
import os
import csv
import io
from datetime import datetime
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    send_file,
    jsonify,
)
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# --- KONFIGURASI UPLOAD FOTO ---
UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Pastikan folder upload ada
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


# Helper: Cek Ekstensi File
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# --- Database Connection Helper ---
def get_db_connection():
    conn = mysql.connector.connect(
        host=app.config["MYSQL_HOST"],
        port=app.config.get("MYSQL_PORT", 3307),
        user=app.config["MYSQL_USER"],
        password=app.config["MYSQL_PASSWORD"],
        database=app.config["MYSQL_DB"],
    )
    return conn


# --- Middleware: Login Required ---
def login_required(f):
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Harap login terlebih dahulu.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    wrapper.__name__ = f.__name__
    return wrapper


# ================= ROUTES =================


@app.route("/")
def index():
    return redirect(url_for("dashboard"))


# 1. LOGIN (Updated: Load Profile Pic ke Session)
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            # Simpan foto profil ke session biar bisa diakses di Base.html
            session["profile_pic"] = user.get("profile_pic")
            return redirect(url_for("dashboard"))
        else:
            flash("Username atau password salah", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# 2. DASHBOARD
@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    year = request.args.get("year", datetime.now().year)
    month = datetime.now().month

    # 1. SUMMARY CARDS
    cursor.execute(
        "SELECT SUM(jumlah) as total FROM transaksi WHERE tipe='pemasukan' AND YEAR(tanggal) = %s",
        (year,),
    )
    total_pemasukan = cursor.fetchone()["total"] or 0

    cursor.execute(
        "SELECT SUM(jumlah) as total FROM transaksi WHERE tipe='pengeluaran' AND YEAR(tanggal) = %s",
        (year,),
    )
    total_pengeluaran = cursor.fetchone()["total"] or 0

    saldo = total_pemasukan - total_pengeluaran

    cursor.execute(
        "SELECT COUNT(*) as total FROM transaksi WHERE YEAR(tanggal) = %s", (year,)
    )
    total_transaksi = cursor.fetchone()["total"]

    # 2. CHARTS DATA (CASHFLOW & KATEGORI)
    cursor.execute(
        "SELECT MONTH(tanggal) as bulan, SUM(CASE WHEN tipe='pemasukan' THEN jumlah ELSE 0 END) as masuk, SUM(CASE WHEN tipe='pengeluaran' THEN jumlah ELSE 0 END) as keluar FROM transaksi WHERE YEAR(tanggal) = %s GROUP BY MONTH(tanggal) ORDER BY bulan ASC",
        (year,),
    )
    cashflow_data = cursor.fetchall()

    cursor.execute(
        "SELECT k.nama_kategori, SUM(t.jumlah) as total FROM transaksi t JOIN kategori k ON t.kategori_id = k.id WHERE t.tipe='pengeluaran' AND YEAR(t.tanggal) = %s GROUP BY k.nama_kategori",
        (year,),
    )
    distribusi_pengeluaran = cursor.fetchall()

    cursor.execute(
        "SELECT k.nama_kategori, SUM(t.jumlah) as total FROM transaksi t JOIN kategori k ON t.kategori_id = k.id WHERE t.tipe='pemasukan' AND YEAR(t.tanggal) = %s GROUP BY k.nama_kategori",
        (year,),
    )
    distribusi_pemasukan = cursor.fetchall()

    # 3. BUDGET MONITORING
    cursor.execute(
        """
        SELECT k.nama_kategori, COALESCE(b.nominal_max, 0) as budget_limit, COALESCE(SUM(t.jumlah), 0) as terpakai
        FROM kategori k LEFT JOIN budget b ON k.id = b.kategori_id
        LEFT JOIN transaksi t ON k.id = t.kategori_id AND t.tipe = 'pengeluaran' AND MONTH(t.tanggal) = %s AND YEAR(t.tanggal) = %s
        WHERE k.tipe = 'pengeluaran'
        GROUP BY k.id, k.nama_kategori, b.nominal_max
        HAVING budget_limit > 0
    """,
        (month, year),
    )
    budget_data = cursor.fetchall()
    for b in budget_data:
        b["persen"] = (
            (b["terpakai"] / b["budget_limit"] * 100) if b["budget_limit"] > 0 else 0
        )

    # 4. DATA TABUNGAN & HUTANG (LIST)
    cursor.execute(
        "SELECT *, (terkumpul / target_rupiah * 100) as persen FROM goals ORDER BY created_at DESC"
    )
    goals_data = cursor.fetchall()

    cursor.execute("SELECT * FROM debts")
    debts_data = cursor.fetchall()

    # 5. FINANCIAL HEALTH CHECK
    health_score = "E"
    health_msg = "Belum ada data pemasukan."
    health_color = "secondary"
    saving_rate = 0
    if total_pemasukan > 0:
        saving_rate = (saldo / total_pemasukan) * 100
        if saving_rate >= 50:
            health_score = "A+"
            health_msg = "Sultan! Keuanganmu sangat luar biasa."
            health_color = "success"
        elif saving_rate >= 30:
            health_score = "A"
            health_msg = "Sangat Sehat! Kamu jago mengatur uang."
            health_color = "success"
        elif saving_rate >= 20:
            health_score = "B"
            health_msg = "Sehat. Pertahankan tabunganmu."
            health_color = "primary"
        elif saving_rate >= 10:
            health_score = "C"
            health_msg = "Cukup. Hati-hati jangan boros lagi."
            health_color = "warning"
        elif saving_rate >= 0:
            health_score = "D"
            health_msg = "Waspada! Uangmu pas-pasan."
            health_color = "warning"
        else:
            health_score = "F"
            health_msg = "Bahaya! Besar pasak daripada tiang."
            health_color = "danger"

    # 6. GAMIFIKASI
    badges = []
    if total_transaksi >= 5:
        badges.append(
            {
                "icon": "fa-book-open",
                "title": "Si Rajin Catat",
                "desc": "Mencatat >5 transaksi",
                "color": "primary",
            }
        )
    if saldo > 0 and total_pemasukan > 0:
        badges.append(
            {
                "icon": "fa-shield-alt",
                "title": "Anti Boros",
                "desc": "Pengeluaran < Pemasukan",
                "color": "success",
            }
        )
    if any(g["persen"] >= 50 for g in goals_data):
        badges.append(
            {
                "icon": "fa-piggy-bank",
                "title": "Penabung Handal",
                "desc": "Target tabungan > 50%",
                "color": "info",
            }
        )
    if any(d["status"] == "lunas" for d in debts_data):
        badges.append(
            {
                "icon": "fa-link",
                "title": "Debt Destroyer",
                "desc": "Berhasil melunasi hutang",
                "color": "warning",
            }
        )
    if saldo > 10000000:
        badges.append(
            {
                "icon": "fa-crown",
                "title": "The Sultan",
                "desc": "Saldo > 10 Juta",
                "color": "warning",
            }
        )

    # 7. TIPS HARIAN
    financial_tips = [
        "Jangan belanjakan uang yang belum kamu hasilkan.",
        "Aturan 50/30/20: Kebutuhan, Keinginan, Tabungan.",
        "Lunasi hutang bunga tinggi dulu.",
        "Investasi pada leher ke atas.",
        "Hemat pangkal kaya.",
    ]
    daily_tip = random.choice(financial_tips)

    # --- 8. DATA CHART TAMBAHAN (BARU) ---

    # A. Chart Komposisi Tabungan
    cursor.execute("SELECT nama_tujuan, terkumpul FROM goals WHERE terkumpul > 0")
    chart_tabungan = cursor.fetchall()

    # B. Chart Hutang vs Piutang (Berdasarkan Sisa Tagihan)
    cursor.execute(
        "SELECT tipe, SUM(jumlah - dibayar) as sisa FROM debts WHERE status='belum' GROUP BY tipe"
    )
    chart_hutang = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        pemasukan=total_pemasukan,
        pengeluaran=total_pengeluaran,
        saldo=saldo,
        total_transaksi=total_transaksi,
        cashflow=cashflow_data,
        distribusi_keluar=distribusi_pengeluaran,
        distribusi_masuk=distribusi_pemasukan,
        budget_monitoring=budget_data,
        savings_goals=goals_data,
        year=year,
        health_score=health_score,
        health_msg=health_msg,
        health_color=health_color,
        badges=badges,
        daily_tip=daily_tip,
        # KIRIM DATA CHART BARU
        chart_tabungan=chart_tabungan,
        chart_hutang=chart_hutang,
    )


# 3. TRANSAKSI (Dengan Export Excel)
@app.route("/transaksi")
@login_required
def transaksi():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    search = request.args.get("search")

    query = "SELECT t.*, k.nama_kategori FROM transaksi t LEFT JOIN kategori k ON t.kategori_id = k.id WHERE 1=1"
    params = []

    if start_date and end_date:
        query += " AND t.tanggal BETWEEN %s AND %s"
        params.extend([start_date, end_date])
    if search:
        query += " AND t.keterangan LIKE %s"
        params.append(f"%{search}%")

    query += " ORDER BY t.tanggal DESC, t.created_at DESC"
    cursor.execute(query, tuple(params))
    data_transaksi = cursor.fetchall()

    cursor.execute("SELECT * FROM kategori ORDER BY tipe, nama_kategori")
    data_kategori = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template(
        "transaksi.html", transaksi=data_transaksi, kategori=data_kategori
    )


@app.route("/transaksi/tambah", methods=["GET", "POST"])
@login_required
def tambah_transaksi():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == "POST":
        # ... (Logika simpan sama seperti sebelumnya) ...
        try:
            cursor.execute(
                "INSERT INTO transaksi (tanggal, jumlah, keterangan, kategori_id, tipe) VALUES (%s, %s, %s, %s, %s)",
                (
                    request.form["tanggal"],
                    request.form["jumlah"],
                    request.form["keterangan"],
                    request.form["kategori_id"],
                    request.form["tipe"],
                ),
            )
            conn.commit()
            flash("Transaksi disimpan", "success")
            return redirect(url_for("transaksi"))
        except Exception as e:
            flash(f"Error: {e}", "danger")

    cursor.execute("SELECT * FROM kategori")
    kategori_list = cursor.fetchall()
    conn.close()
    return render_template(
        "tambah_transaksi.html",
        kategori=kategori_list,
        today=datetime.now().strftime("%Y-%m-%d"),
    )


@app.route("/transaksi/edit/<int:id>", methods=["POST"])
@login_required
def edit_transaksi(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE transaksi SET tanggal=%s, jumlah=%s, keterangan=%s, kategori_id=%s, tipe=%s WHERE id=%s",
        (
            request.form["tanggal"],
            request.form["jumlah"],
            request.form["keterangan"],
            request.form["kategori_id"],
            request.form["tipe"],
            id,
        ),
    )
    conn.commit()
    conn.close()
    flash("Transaksi diperbarui!", "success")
    return redirect(url_for("transaksi"))


@app.route("/transaksi/hapus/<int:id>")
@login_required
def hapus_transaksi(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transaksi WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    flash("Transaksi dihapus", "success")
    return redirect(url_for("transaksi"))


# --- FITUR BARU 1: EXPORT EXCEL (CSV) ---
@app.route("/transaksi/export")
@login_required
def export_csv():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Export semua data (bisa disesuaikan dengan filter jika mau)
    cursor.execute(
        "SELECT t.tanggal, k.nama_kategori, t.keterangan, t.tipe, t.jumlah FROM transaksi t LEFT JOIN kategori k ON t.kategori_id = k.id ORDER BY t.tanggal DESC"
    )
    transaksi = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Tanggal", "Kategori", "Keterangan", "Tipe", "Jumlah"])
    for t in transaksi:
        writer.writerow(
            [t["tanggal"], t["nama_kategori"], t["keterangan"], t["tipe"], t["jumlah"]]
        )

    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8")),
        mimetype="text/csv",
        as_attachment=True,
        download_name="laporan_keuangan.csv",
    )


# --- FITUR BARU 2: TABUNGAN (TARGET GOALS) ---
@app.route("/tabungan", methods=["GET", "POST"])
@login_required
def tabungan():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        cursor.execute(
            "INSERT INTO goals (nama_tujuan, target_rupiah) VALUES (%s, %s)",
            (request.form["nama_tujuan"], request.form["target_rupiah"]),
        )
        conn.commit()
        flash("Target tabungan berhasil dibuat!", "success")
        return redirect(url_for("tabungan"))

    cursor.execute(
        "SELECT *, (terkumpul / target_rupiah * 100) as persen FROM goals ORDER BY created_at DESC"
    )
    goals = cursor.fetchall()
    conn.close()
    return render_template("tabungan.html", goals=goals)


@app.route("/tabungan/setor/<int:id>", methods=["POST"])
@login_required
def setor_tabungan(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE goals SET terkumpul = terkumpul + %s WHERE id = %s",
        (request.form["nominal"], id),
    )
    conn.commit()
    conn.close()
    flash("Berhasil menyetor tabungan!", "success")
    return redirect(url_for("tabungan"))


@app.route("/tabungan/hapus/<int:id>")
@login_required
def hapus_tabungan(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM goals WHERE id = %s", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("tabungan"))


# --- FITUR BARU 3: PROFIL & UPLOAD FOTO ---
@app.route("/profil", methods=["GET", "POST"])
@login_required
def profil():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    user_id = session["user_id"]

    # Ambil data user terbaru
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()

    if request.method == "POST":
        username_baru = request.form["username"]
        password_lama = request.form.get("password_lama")
        password_baru = request.form.get("password_baru")

        # 1. Handle Upload Foto (Sama seperti sebelumnya)
        file = request.files.get("foto")
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            ext = filename.rsplit(".", 1)[1].lower()
            new_filename = f"user_{user_id}.{ext}"
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], new_filename))
            cursor.execute(
                "UPDATE users SET profile_pic=%s WHERE id=%s", (new_filename, user_id)
            )
            session["profile_pic"] = new_filename

        # 2. Update Username
        if username_baru != user["username"]:
            cursor.execute(
                "UPDATE users SET username=%s WHERE id=%s", (username_baru, user_id)
            )
            session["username"] = username_baru

        # 3. Handle Ganti Password (KEAMANAN)
        if password_baru:
            if not password_lama:
                flash("Masukkan password lama untuk mengganti password!", "danger")
            elif not check_password_hash(user["password"], password_lama):
                flash("Password lama salah! Gagal mengganti password.", "danger")
            else:
                hashed_pw = generate_password_hash(password_baru)
                cursor.execute(
                    "UPDATE users SET password=%s WHERE id=%s", (hashed_pw, user_id)
                )
                flash("Password berhasil diganti!", "success")
        else:
            flash("Profil diperbarui (tanpa ganti password).", "success")

        conn.commit()
        return redirect(url_for("profil"))

    conn.close()
    return render_template("profile.html", user=user)


# --- ANGGARAN & KATEGORI ROUTES ---
@app.route("/anggaran", methods=["GET", "POST"])
@login_required
def anggaran():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == "POST":
        cursor.execute(
            "SELECT id FROM budget WHERE kategori_id = %s",
            (request.form["kategori_id"],),
        )
        existing = cursor.fetchone()
        if existing:
            cursor.execute(
                "UPDATE budget SET nominal_max = %s WHERE kategori_id = %s",
                (request.form["nominal"], request.form["kategori_id"]),
            )
        else:
            cursor.execute(
                "INSERT INTO budget (kategori_id, nominal_max) VALUES (%s, %s)",
                (request.form["kategori_id"], request.form["nominal"]),
            )
        conn.commit()
        flash("Budget disimpan!", "success")
        return redirect(url_for("anggaran"))

    cursor.execute(
        "SELECT k.id, k.nama_kategori, b.nominal_max FROM kategori k LEFT JOIN budget b ON k.id = b.kategori_id WHERE k.tipe = 'pengeluaran' ORDER BY k.nama_kategori"
    )
    data_budget = cursor.fetchall()
    conn.close()
    return render_template("anggaran.html", budgets=data_budget)


@app.route("/anggaran/hapus/<int:kategori_id>")
@login_required
def hapus_anggaran(kategori_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM budget WHERE kategori_id = %s", (kategori_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("anggaran"))


@app.route("/kategori", methods=["GET", "POST"])
@login_required
def kategori():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == "POST":
        cursor.execute(
            "INSERT INTO kategori (nama_kategori, tipe) VALUES (%s, %s)",
            (request.form["nama_kategori"], request.form["tipe"]),
        )
        conn.commit()
        flash("Kategori ditambahkan", "success")
        return redirect(url_for("kategori"))
    cursor.execute("SELECT * FROM kategori ORDER BY tipe, nama_kategori")
    data_kategori = cursor.fetchall()
    conn.close()
    return render_template("kategori.html", kategori=data_kategori)


@app.route("/kategori/hapus/<int:id>")
@login_required
def hapus_kategori(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM kategori WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    flash("Kategori dihapus", "success")
    return redirect(url_for("kategori"))


@app.route("/kategori/edit/<int:id>", methods=["POST"])
@login_required
def edit_kategori(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE kategori SET nama_kategori=%s, tipe=%s WHERE id=%s",
        (request.form["nama_kategori"], request.form["tipe"], id),
    )
    conn.commit()
    conn.close()
    flash("Kategori diupdate", "success")
    return redirect(url_for("kategori"))


# --- 1. FITUR HUTANG / PIUTANG ---
@app.route("/hutang", methods=["GET", "POST"])
@login_required
def hutang():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Tambah Data Baru
    if request.method == "POST":
        nama = request.form["nama"]
        tipe = request.form["tipe"]
        jumlah = request.form["jumlah"]
        jatuh_tempo = request.form["jatuh_tempo"]
        keterangan = request.form["keterangan"]

        # Default dibayar = 0
        cursor.execute(
            "INSERT INTO debts (nama, tipe, jumlah, jatuh_tempo, keterangan, dibayar) VALUES (%s, %s, %s, %s, %s, 0)",
            (nama, tipe, jumlah, jatuh_tempo, keterangan),
        )
        conn.commit()
        flash("Data hutang/piutang berhasil disimpan!", "success")
        return redirect(url_for("hutang"))

    # Ambil Data (Hitung Persentase Pembayaran)
    cursor.execute(
        """
        SELECT *, 
        (dibayar / jumlah * 100) as persen,
        (jumlah - dibayar) as sisa
        FROM debts 
        ORDER BY status ASC, jatuh_tempo ASC
    """
    )
    data_debts = cursor.fetchall()
    conn.close()
    return render_template("hutang.html", debts=data_debts)


@app.route("/hutang/bayar/<int:id>", methods=["POST"])
@login_required
def bayar_cicilan(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Ambil nominal bayar dari form
    bayar = float(request.form["nominal"])

    # Ambil data hutang saat ini
    cursor.execute("SELECT * FROM debts WHERE id = %s", (id,))
    debt = cursor.fetchone()

    if debt:
        total_baru = float(debt["dibayar"]) + bayar

        # Cek apakah lunas? (Jika bayar >= jumlah total)
        status_baru = "lunas" if total_baru >= float(debt["jumlah"]) else "belum"

        # Update Database
        cursor.execute(
            "UPDATE debts SET dibayar = %s, status = %s WHERE id = %s",
            (total_baru, status_baru, id),
        )
        conn.commit()
        flash(f"Berhasil mencatat pembayaran sebesar Rp {bayar:,.0f}", "success")

    conn.close()
    return redirect(url_for("hutang"))


@app.route("/hutang/lunas/<int:id>")
@login_required
def lunas_hutang(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Toggle Status (Belum <-> Lunas)
    cursor.execute(
        "UPDATE debts SET status = IF(status='belum', 'lunas', 'belum') WHERE id = %s",
        (id,),
    )
    conn.commit()
    conn.close()
    flash("Status pembayaran diperbarui!", "success")
    return redirect(url_for("hutang"))


@app.route("/hutang/hapus/<int:id>")
@login_required
def hapus_hutang(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM debts WHERE id = %s", (id,))
    conn.commit()
    conn.close()
    flash("Data dihapus.", "warning")
    return redirect(url_for("hutang"))


# --- 2. FITUR KALENDER KEUANGAN ---
@app.route("/kalender")
@login_required
def kalender():
    return render_template("kalender.html")


# API untuk mengirim data transaksi ke FullCalendar.js
@app.route("/api/transaksi")
@login_required
def api_transaksi():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Ambil semua transaksi
    cursor.execute(
        "SELECT t.tanggal, k.nama_kategori, t.jumlah, t.tipe FROM transaksi t JOIN kategori k ON t.kategori_id = k.id"
    )
    data = cursor.fetchall()
    conn.close()

    events = []
    for d in data:
        # Format Judul: "Rp 50.000 (Makan)"
        judul = f"Rp {d['jumlah']:,.0f} ({d['nama_kategori']})"

        # Warna Event: Hijau (Masuk), Merah (Keluar)
        warna = "#11998e" if d["tipe"] == "pemasukan" else "#ff416c"

        events.append(
            {
                "title": judul,
                "start": d["tanggal"].strftime("%Y-%m-%d"),
                "color": warna,
                "allDay": True,
            }
        )

    return jsonify(events)


@app.route("/langganan", methods=["GET", "POST"])
@login_required
def langganan():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Tambah Langganan Baru
    if request.method == "POST":
        nama = request.form["nama_layanan"]
        biaya = request.form["biaya"]
        siklus = request.form["siklus"]
        tanggal = request.form["tanggal_tagihan"]
        ket = request.form["keterangan"]

        cursor.execute(
            "INSERT INTO subscriptions (nama_layanan, biaya, siklus, tanggal_tagihan, keterangan) VALUES (%s, %s, %s, %s, %s)",
            (nama, biaya, siklus, tanggal, ket),
        )
        conn.commit()
        flash("Langganan berhasil ditambahkan!", "success")
        return redirect(url_for("langganan"))

    # Ambil Data
    cursor.execute("SELECT * FROM subscriptions ORDER BY tanggal_tagihan ASC")
    subs = cursor.fetchall()

    # Hitung Total Tagihan Bulanan (Estimasi)
    total_bulanan = 0
    for s in subs:
        if s["siklus"] == "bulanan":
            total_bulanan += s["biaya"]
        else:  # Jika tahunan, dibagi 12
            total_bulanan += s["biaya"] / 12

    conn.close()
    return render_template(
        "langganan.html", subscriptions=subs, total_bulanan=total_bulanan
    )


@app.route("/langganan/hapus/<int:id>")
@login_required
def hapus_langganan(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM subscriptions WHERE id = %s", (id,))
    conn.commit()
    conn.close()
    flash("Langganan berhenti/dihapus.", "warning")
    return redirect(url_for("langganan"))


# --- 2. KALKULATOR MIMPI (FINANCIAL CALCULATOR) ---
@app.route("/kalkulator")
@login_required
def kalkulator():
    # Tidak butuh database, murni logika di Frontend
    return render_template("kalkulator.html")


if __name__ == "__main__":
    app.run(debug=True)
