from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB = "sewa.db"

produk = [
    {"id": 1, "nama": "Canon EOS R6",       "harga": "250.000", "gambar": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?q=80&w=1200"},
    {"id": 2, "nama": "Sony A7 III",         "harga": "300.000", "gambar": "https://images.unsplash.com/photo-1502920917128-1aa500764cbd?q=80&w=1200"},
    {"id": 3, "nama": "Drone DJI Mavic",     "harga": "500.000", "gambar": "https://images.unsplash.com/photo-1473968512647-3e447244af8f?q=80&w=1200"},
    {"id": 4, "nama": "Lighting Studio",     "harga": "100.000", "gambar": "https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?q=80&w=1200"},
    {"id": 5, "nama": "Tripod Profesional",  "harga": "50.000",  "gambar": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?q=80&w=1200"},
    {"id": 6, "nama": "Lensa Canon 70-200",  "harga": "150.000", "gambar": "https://images.unsplash.com/photo-1510127034890-ba27508e9f1c?q=80&w=1200"},
]

def init_db():
    con = sqlite3.connect(DB)
    con.execute("""
        CREATE TABLE IF NOT EXISTS pesanan (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            nama     TEXT,
            telepon  TEXT,
            barang   TEXT,
            total    TEXT,
            tanggal  TEXT
        )
    """)
    con.commit()
    con.close()

init_db()

# ── Halaman utama ──────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")

# ── Daftar produk ──────────────────────────────────────────────
@app.route("/produk")
def produk_page():
    return render_template("produk.html", produk=produk)

# ── Keranjang ──────────────────────────────────────────────────
@app.route("/keranjang/<int:id>")
def keranjang(id):
    item = next((p for p in produk if p["id"] == id), None)
    if item is None:
        return "Produk tidak ditemukan", 404
    return render_template("keranjang.html", cart=[item], total=item["harga"])

# ── Checkout (GET = tampilkan form, POST = simpan & redirect struk) ──
@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if request.method == "POST":
        nama      = request.form.get("nama")
        telepon   = request.form.get("telepon")
        barang    = request.form.get("barang")
        total     = request.form.get("total")
        tanggal   = datetime.now().strftime("%Y-%m-%d %H:%M")

        con = sqlite3.connect(DB)
        con.execute(
            "INSERT INTO pesanan (nama, telepon, barang, total, tanggal) VALUES (?,?,?,?,?)",
            (nama, telepon, barang, total, tanggal)
        )
        con.commit()
        con.close()

        return redirect(url_for("struk", nama=nama, telepon=telepon,
                                 barang=barang, total=total))

    # GET – ambil data dari query string yg dikirim keranjang
    barang = request.args.get("barang", "")
    total  = request.args.get("total", "0")
    return render_template("checkout.html", barang=barang, total=total)

# ── Struk ──────────────────────────────────────────────────────
@app.route("/struk")
def struk():
    nama    = request.args.get("nama")
    telepon = request.args.get("telepon")
    barang  = request.args.get("barang")
    total   = request.args.get("total")
    return render_template("struk.html", nama=nama, telepon=telepon,
                           barang=barang, total=total)

# ── Admin ──────────────────────────────────────────────────────
@app.route("/admin")
def admin():
    con  = sqlite3.connect(DB)
    data = con.execute("SELECT * FROM pesanan ORDER BY id DESC").fetchall()
    con.close()
    return render_template("admin.html", data=data, total_penyewa=len(data))

if __name__ == "__main__":
    app.run(debug=True)