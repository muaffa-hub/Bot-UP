"""Mencatat pekerjaan print dan menghitung kertas yang terpakai."""

from database import buka_database, sekarang
from hitung import format_jumlah, format_rupiah, harga_a5
from stok import ambil_barang, peringatan, simpan_mutasi


def hitung_kertas(ukuran, jumlah):
    """Jumlah lembar A4 yang terpakai. Dua lembar A5 memakai satu lembar A4."""
    if ukuran == "a4":
        return jumlah
    return (jumlah + 1) // 2  # +1 supaya jumlah ganjil dibulatkan ke atas


def catat_print(ukuran, jenis, berhasil, gagal, petugas_id):
    """Simpan pekerjaan print dan kurangi stok kertas. Mengembalikan pesan untuk petugas."""
    jumlah = berhasil + gagal
    kertas = hitung_kertas(ukuran, jumlah)

    with buka_database() as db:
        db.execute("BEGIN IMMEDIATE")
        harga_a4 = db.execute("SELECT harga_a4 FROM tarif_print WHERE jenis = ?", (jenis,)).fetchone()["harga_a4"]
        harga = harga_a4 if ukuran == "a4" else harga_a5(harga_a4)
        total = harga * berhasil  # lembar gagal tidak ditagih

        barang = ambil_barang(db, "kertas")
        sisa = simpan_mutasi(db, barang, "keluar", kertas, petugas_id, f"print {ukuran} {jenis}")
        db.execute(
            "INSERT INTO cetak (ukuran, jenis, lembar_berhasil, lembar_gagal, kertas_terpakai, total_harga, petugas_id, waktu)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (ukuran, jenis, berhasil, gagal, kertas, total, petugas_id, sekarang().isoformat(timespec="seconds")),
        )

    pesan = f"Kertas terpakai {kertas} lembar"
    if ukuran == "a5":
        pesan += f" A4 untuk {jumlah} lembar A5"
    if gagal:
        pesan += f" ({berhasil} berhasil, {gagal} gagal)"
    pesan += f".\nTotal {format_rupiah(total)}. Sisa kertas {format_jumlah(sisa, 'lembar')}."
    return pesan + peringatan(barang, sisa)
