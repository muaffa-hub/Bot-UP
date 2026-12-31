"""Membuat dan membuka database SQLite."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "bot_up.db"

LEMBAR_PER_RIM = 500
UKURAN_BAJU = ["s", "m", "l", "xl"]
WIB = timezone(timedelta(hours=7))

TABEL = """
CREATE TABLE IF NOT EXISTS produk (
    id            INTEGER PRIMARY KEY,
    nama          TEXT NOT NULL UNIQUE,
    kategori      TEXT NOT NULL,
    harga         INTEGER,
    stok          INTEGER NOT NULL DEFAULT 0 CHECK (stok >= 0),
    satuan        TEXT NOT NULL DEFAULT 'buah',
    batas_minimum INTEGER NOT NULL DEFAULT 5,
    kondisi       TEXT NOT NULL DEFAULT 'baik',
    aktif         INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS tarif_print (
    jenis    TEXT PRIMARY KEY,
    harga_a4 INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS mutasi_stok (
    id         INTEGER PRIMARY KEY,
    produk_id  INTEGER NOT NULL REFERENCES produk (id),
    jenis      TEXT NOT NULL CHECK (jenis IN ('masuk', 'keluar', 'gagal')),
    jumlah     INTEGER NOT NULL CHECK (jumlah > 0),
    petugas_id INTEGER NOT NULL,
    waktu      TEXT NOT NULL,
    keterangan TEXT
);
CREATE TABLE IF NOT EXISTS cetak (
    id              INTEGER PRIMARY KEY,
    ukuran          TEXT NOT NULL CHECK (ukuran IN ('a4', 'a5')),
    jenis           TEXT NOT NULL REFERENCES tarif_print (jenis),
    lembar_berhasil INTEGER NOT NULL,
    lembar_gagal    INTEGER NOT NULL DEFAULT 0,
    kertas_terpakai INTEGER NOT NULL,
    total_harga     INTEGER NOT NULL,
    petugas_id      INTEGER NOT NULL,
    waktu           TEXT NOT NULL
);
"""


def sekarang():
    """Waktu saat ini dalam WIB."""
    return datetime.now(WIB)


@contextmanager
def buka_database():
    """Buka koneksi, simpan perubahan kalau berhasil, batalkan kalau error."""
    koneksi = sqlite3.connect(DB_PATH)
    koneksi.row_factory = sqlite3.Row  # supaya kolom bisa dibaca dengan nama
    koneksi.execute("PRAGMA foreign_keys = ON")
    try:
        with koneksi:
            yield koneksi
    finally:
        koneksi.close()


def produk_awal():
    """Daftar barang UP: (nama, kategori, harga, satuan, batas_minimum)."""
    barang = [
        ("mug", "merchandise", 15000, "buah", 5),
        ("pin-bulat", "merchandise", 3000, "buah", 5),
        ("gantungan-kunci", "merchandise", 3000, "buah", 5),
        ("totebag", "merchandise", 15000, "buah", 5),
        ("kertas", "bahan", None, "lembar", LEMBAR_PER_RIM),
    ]
    # Harga naik setiap satu tingkat ukuran: kaus Rp3.000, hoodie Rp5.000
    for tingkat, ukuran in enumerate(UKURAN_BAJU):
        barang.append((f"kaus-{ukuran}", "merchandise", 70000 + 3000 * tingkat, "buah", 5))
        barang.append((f"hoodie-{ukuran}", "merchandise", 150000 + 5000 * tingkat, "buah", 5))
    return barang


def siapkan_database():
    """Buat tabel dan isi data awal. Data yang sudah ada tidak ditimpa."""
    with buka_database() as db:
        db.executescript(TABEL)
        db.executemany(
            "INSERT OR IGNORE INTO produk (nama, kategori, harga, satuan, batas_minimum) VALUES (?, ?, ?, ?, ?)",
            produk_awal(),
        )
        db.executemany(
            "INSERT OR IGNORE INTO tarif_print (jenis, harga_a4) VALUES (?, ?)",
            [("warna", 1000), ("hitamputih", 500)],
        )
