"""Perhitungan dan format angka yang dipakai bersama."""

from database import LEMBAR_PER_RIM


def format_rupiah(angka):
    """15000 menjadi 'Rp15.000'."""
    return "Rp" + f"{angka:,}".replace(",", ".")


def format_jumlah(jumlah, satuan):
    """Kertas ditulis dalam rim dan lembar, barang lain cukup angkanya."""
    if satuan != "lembar":
        return str(jumlah)
    rim, lembar = divmod(jumlah, LEMBAR_PER_RIM)
    if rim and lembar:
        return f"{rim} rim {lembar} lembar"
    return f"{rim} rim" if rim else f"{lembar} lembar"


def harga_a5(harga_a4):
    """Setengah harga A4, dibulatkan ke atas ke kelipatan Rp500."""
    setengah = harga_a4 / 2
    kelipatan = int(setengah // 500)
    if setengah % 500 > 0:
        kelipatan += 1
    return kelipatan * 500
