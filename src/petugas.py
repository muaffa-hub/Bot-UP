"""Perintah khusus petugas UP."""

from telebot.util import extract_command

from cetak import catat_print
from config import ADMIN_IDS
from stok import ubah_stok

JUMLAH_MAKSIMAL = 100_000


def baca_angka(teks):
    """Ubah teks menjadi angka 1 sampai 100.000. None kalau tidak valid."""
    if teks.isdecimal() and 0 < int(teks) <= JUMLAH_MAKSIMAL:
        return int(teks)
    return None


def baca_perintah(teks):
    """Ambil (nama, jumlah) dari '/masuk mug 10' atau '/masuk 10 mug'. None kalau salah."""
    bagian = teks.lower().split()[1:]  # buang '/masuk', sisakan nama dan jumlah
    if len(bagian) != 2:
        return None
    nama, angka = bagian
    if nama.isdecimal():
        nama, angka = angka, nama
    jumlah = baca_angka(angka)
    return (nama, jumlah) if jumlah else None


def baca_print(teks):
    """'/print a4 warna 20 gagal 2' menjadi ('a4', 'warna', 20, 2). None kalau salah."""
    bagian = teks.lower().replace("hitam putih", "hitamputih").split()[1:]
    if len(bagian) == 3:
        bagian += ["gagal", "0"]  # bagian gagal boleh tidak ditulis
    if len(bagian) != 5 or bagian[3] != "gagal":
        return None
    ukuran, jenis, berhasil, _, gagal = bagian
    if ukuran not in ("a4", "a5") or jenis not in ("warna", "hitamputih"):
        return None
    berhasil = baca_angka(berhasil)
    gagal = 0 if gagal == "0" else baca_angka(gagal)
    if berhasil is None or gagal is None:
        return None
    return ukuran, jenis, berhasil, gagal


def daftarkan(bot):
    """Pasang semua perintah petugas ke bot."""

    def ditolak(message):
        """Balas penolakan dan kembalikan True kalau pengirim bukan petugas."""
        if message.from_user.id in ADMIN_IDS:
            return False
        bot.reply_to(message, "Maaf, perintah ini khusus petugas UP.")
        return True

    @bot.message_handler(commands=["masuk", "keluar", "gagal"])
    def catat_stok(message):
        if ditolak(message):
            return

        jenis = extract_command(message.text)
        isi = baca_perintah(message.text)
        if isi is None:
            bot.reply_to(message, f"Format salah. Contoh: /{jenis} mug 3")
            return

        nama, jumlah = isi
        try:
            pesan = ubah_stok(nama, jenis, jumlah, message.from_user.id)
        except ValueError as error:
            pesan = str(error)
        bot.reply_to(message, pesan)

    @bot.message_handler(commands=["print"])
    def catat_pekerjaan_print(message):
        if ditolak(message):
            return

        isi = baca_print(message.text)
        if isi is None:
            bot.reply_to(message, "Format salah. Contoh:\n/print a4 warna 20\n/print a5 hitamputih 5 gagal 2")
            return

        try:
            pesan = catat_print(*isi, message.from_user.id)
        except ValueError as error:
            pesan = str(error)
        bot.reply_to(message, pesan)
