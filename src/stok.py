"""Aturan perubahan stok. Tidak berisi kode Telegram supaya mudah diuji."""

from database import LEMBAR_PER_RIM, buka_database, sekarang
from hitung import format_jumlah


def ubah_stok(nama, jenis, jumlah, petugas_id):
    """Ubah stok dan catat mutasinya. Jenis: 'masuk', 'keluar', atau 'gagal'.

    Mengembalikan pesan untuk petugas. ValueError muncul kalau barang
    tidak ada atau stoknya kurang.
    """
    with buka_database() as db:
        # Kunci database supaya dua petugas tidak mengubah stok bersamaan
        db.execute("BEGIN IMMEDIATE")
        produk = db.execute(
            "SELECT * FROM produk WHERE nama = ? AND aktif = 1", (nama,)
        ).fetchone()
        if produk is None:
            raise ValueError(f"Barang '{nama}' tidak ditemukan. Ketik /stok untuk melihat nama barang.")

        satuan = produk["satuan"]
        if jenis == "masuk":
            if satuan == "lembar":
                jumlah = jumlah * LEMBAR_PER_RIM  # kertas masuk dihitung per rim
            stok_baru = produk["stok"] + jumlah
        else:
            stok_baru = produk["stok"] - jumlah
            if stok_baru < 0:
                sisa = format_jumlah(produk["stok"], satuan)
                raise ValueError(f"Stok tidak cukup. Sisa stok {nama} {sisa}.")

        db.execute("UPDATE produk SET stok = ? WHERE id = ?", (stok_baru, produk["id"]))
        db.execute(
            "INSERT INTO mutasi_stok (produk_id, jenis, jumlah, petugas_id, waktu) VALUES (?, ?, ?, ?, ?)",
            (produk["id"], jenis, jumlah, petugas_id, sekarang().isoformat(timespec="seconds")),
        )

    pesan = f"Tercatat: {nama} {jenis} {format_jumlah(jumlah, satuan)}. Sisa stok {format_jumlah(stok_baru, satuan)}."
    if stok_baru <= produk["batas_minimum"]:
        pesan += f"\nPeringatan: stok {nama} menipis."
    return pesan
