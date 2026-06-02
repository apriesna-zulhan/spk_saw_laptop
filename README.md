# SPK Pemilihan Laptop – Metode SAW

Sistem Pendukung Keputusan Pemilihan Laptop untuk Kebutuhan Operasional Perusahaan
menggunakan metode **Simple Additive Weighting (SAW)**.

## Kriteria

| Kode | Kriteria        | Sifat   | Bobot |
|------|-----------------|---------|-------|
| C1   | Harga Laptop    | Cost    | 0.35  |
| C2   | Kapasitas RAM   | Benefit | 0.25  |
| C3   | Kapasitas SSD   | Benefit | 0.20  |
| C4   | Berat Fisik     | Cost    | 0.20  |

## Cara Menjalankan

### 1. Pastikan Python 3 sudah terinstall

```bash
python --version
```

### 2. Install dependensi

```bash
pip install -r requirements.txt
```

### 3. Jalankan aplikasi

```bash
python app.py
```

### 4. Buka browser

```
http://127.0.0.1:5000
```

## Struktur Proyek

```
spk_laptop/
├── app.py              ← Logika utama Flask + SAW
├── requirements.txt    ← Dependensi Python
├── spk_laptop.db       ← Database SQLite (auto-dibuat saat pertama run)
├── README.md
└── templates/
    └── index.html      ← Tampilan UI Bootstrap 5
```

## Teknologi

- **Python 3** + **Flask** – Backend web framework
- **SQLite** (built-in `sqlite3`) – Database lokal file
- **Bootstrap 5** – Frontend UI
