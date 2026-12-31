"""Aturan perubahan stok. Tidak berisi kode Telegram supaya mudah diuji."""

from database import LEMBAR_PER_RIM, buka_database, sekarang
from hitung import format_jumlah


def ambil_barang(db, nama):
    """Cari barang yang masih aktif. ValueError kalau tidak ada."""
    barang = db.execute("SELECT * FROM produk WHERE nama = ? AND aktif = 1", (nama,)).fetchone()
    if barang is None:
        raise ValueError(f"Barang '{nama}' tidak ditemukan. Ketik /stok untuk melihat nama barang.")
    return barang


def simpan_mutasi(db, barang, jenis, jumlah, petugas_id, keterangan=None):
    """Ubah stok, catat mutasinya, lalu kembalikan stok baru. ValueError kalau stok kurang."""
    if jenis == "masuk":
        stok_baru = barang["stok"] + jumlah
    else:
        stok_baru = barang["stok"] - jumlah
    if stok_baru < 0:
        sisa = format_jumlah(barang["stok"], barang["satuan"])
        raise ValueError(f"Stok tidak cukup. Sisa stok {barang['nama']} {sisa}.")

    db.execute("UPDATE produk SET stok = ? WHERE id = ?", (stok_baru, barang["id"]))
    db.execute(
        "INSERT INTO mutasi_stok (produk_id, jenis, jumlah, petugas_id, waktu, keterangan) VALUES (?, ?, ?, ?, ?, ?)",
        (barang["id"], jenis, jumlah, petugas_id, sekarang().isoformat(timespec="seconds"), keterangan),
    )
    return stok_baru


def peringatan(barang, stok_baru):
    """Kalimat tambahan kalau stok sudah menyentuh batas minimum."""
    if stok_baru <= barang["batas_minimum"]:
        return f"\nPeringatan: stok {barang['nama']} menipis."
    return ""


def ubah_stok(nama, jenis, jumlah, petugas_id):
    """Catat barang 'masuk', 'keluar', atau 'gagal'. Mengembalikan pesan untuk petugas."""
    with buka_database() as db:
        # Kunci database supaya dua petugas tidak mengubah stok bersamaan
        db.execute("BEGIN IMMEDIATE")
        barang = ambil_barang(db, nama)
        satuan = barang["satuan"]
        if jenis == "masuk" and satuan == "lembar":
            jumlah = jumlah * LEMBAR_PER_RIM  # kertas masuk dihitung per rim
        stok_baru = simpan_mutasi(db, barang, jenis, jumlah, petugas_id)

    pesan = f"Tercatat: {nama} {jenis} {format_jumlah(jumlah, satuan)}. Sisa stok {format_jumlah(stok_baru, satuan)}."
    return pesan + peringatan(barang, stok_baru)
