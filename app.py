from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'spk_laptop_secret_key'

# ============================================================
# KONFIGURASI BOBOT KRITERIA (hardcoded)
# C1: Harga (Cost), C2: RAM (Benefit), C3: SSD (Benefit), C4: Berat (Cost)
# ============================================================
BOBOT = {
    'C1': 0.35,  # Harga
    'C2': 0.25,  # RAM
    'C3': 0.20,  # SSD
    'C4': 0.20,  # Berat
}

DATABASE = 'spk_laptop.db'


# ============================================================
# INISIALISASI DATABASE
# ============================================================
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Buat database dan tabel jika belum ada."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alternatif (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            nama     TEXT    NOT NULL,
            harga    REAL    NOT NULL,
            ram      REAL    NOT NULL,
            ssd      REAL    NOT NULL,
            berat    REAL    NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


# ============================================================
# LOGIKA PERHITUNGAN SAW
# ============================================================
def hitung_saw(data):
    """
    Menghitung normalisasi matriks dan skor akhir SAW.
    - Cost  : nilai_min / nilai_i
    - Benefit: nilai_i  / nilai_max
    Mengembalikan (normalisasi, ranking)
    """
    if not data:
        return [], []

    # Ambil nilai per kriteria
    harga_list = [row['harga'] for row in data]
    ram_list   = [row['ram']   for row in data]
    ssd_list   = [row['ssd']   for row in data]
    berat_list = [row['berat'] for row in data]

    # Referensi normalisasi
    min_harga = min(harga_list)
    max_ram   = max(ram_list)
    max_ssd   = max(ssd_list)
    min_berat = min(berat_list)

    normalisasi = []
    for row in data:
        # C1 Cost  : min / xi
        r1 = round(min_harga / row['harga'], 4) if row['harga'] != 0 else 0
        # C2 Benefit: xi / max
        r2 = round(row['ram']   / max_ram,   4) if max_ram   != 0 else 0
        # C3 Benefit: xi / max
        r3 = round(row['ssd']   / max_ssd,   4) if max_ssd   != 0 else 0
        # C4 Cost  : min / xi
        r4 = round(min_berat / row['berat'], 4) if row['berat'] != 0 else 0

        skor = round(
            BOBOT['C1'] * r1 +
            BOBOT['C2'] * r2 +
            BOBOT['C3'] * r3 +
            BOBOT['C4'] * r4,
            4
        )

        normalisasi.append({
            'id'   : row['id'],
            'nama' : row['nama'],
            'r1'   : r1,
            'r2'   : r2,
            'r3'   : r3,
            'r4'   : r4,
            'skor' : skor,
            # Detail rumus untuk ditampilkan di tabel
            'rumus_r1': f"{min_harga:,.0f} / {row['harga']:,.0f}",
            'rumus_r2': f"{row['ram']:,.0f} / {max_ram:,.0f}",
            'rumus_r3': f"{row['ssd']:,.0f} / {max_ssd:,.0f}",
            'rumus_r4': f"{min_berat} / {row['berat']}",
        })

    # Ranking: urutkan skor tertinggi
    ranking = sorted(normalisasi, key=lambda x: x['skor'], reverse=True)
    for i, item in enumerate(ranking, start=1):
        item['peringkat'] = i

    return normalisasi, ranking


# ============================================================
# ROUTES
# ============================================================
@app.route('/', methods=['GET'])
def index():
    conn = get_db()
    data = conn.execute('SELECT * FROM alternatif ORDER BY id').fetchall()
    conn.close()

    normalisasi, ranking = hitung_saw(data)

    return render_template(
        'index.html',
        data=data,
        normalisasi=normalisasi,
        ranking=ranking,
        bobot=BOBOT
    )


@app.route('/tambah', methods=['POST'])
def tambah():
    nama  = request.form.get('nama', '').strip()
    harga = request.form.get('harga', '').strip()
    ram   = request.form.get('ram',   '').strip()
    ssd   = request.form.get('ssd',   '').strip()
    berat = request.form.get('berat', '').strip()

    if not all([nama, harga, ram, ssd, berat]):
        flash('Semua field wajib diisi!', 'danger')
        return redirect(url_for('index'))

    try:
        harga = float(harga)
        ram   = float(ram)
        ssd   = float(ssd)
        berat = float(berat)
    except ValueError:
        flash('Harga, RAM, SSD, dan Berat harus berupa angka!', 'danger')
        return redirect(url_for('index'))

    conn = get_db()
    conn.execute(
        'INSERT INTO alternatif (nama, harga, ram, ssd, berat) VALUES (?, ?, ?, ?, ?)',
        (nama, harga, ram, ssd, berat)
    )
    conn.commit()
    conn.close()

    flash(f'Laptop "{nama}" berhasil ditambahkan!', 'success')
    return redirect(url_for('index'))


@app.route('/hapus/<int:id>', methods=['POST'])
def hapus(id):
    conn = get_db()
    row = conn.execute('SELECT nama FROM alternatif WHERE id = ?', (id,)).fetchone()
    if row:
        conn.execute('DELETE FROM alternatif WHERE id = ?', (id,))
        conn.commit()
        flash(f'Laptop "{row["nama"]}" berhasil dihapus!', 'success')
    else:
        flash('Data tidak ditemukan!', 'danger')
    conn.close()
    return redirect(url_for('index'))


# ============================================================
# MAIN
# ============================================================
if __name__ == '__main__':
    init_db()
    print("=" * 55)
    print("  SPK Pemilihan Laptop - Metode SAW")
    print("  Database: spk_laptop.db (SQLite lokal)")
    print("  Akses   : http://127.0.0.1:5000")
    print("=" * 55)
    app.run(debug=True)
