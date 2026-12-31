"""Perintah khusus petugas UP."""

from telebot.util import extract_command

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


def daftarkan(bot):
    """Pasang semua perintah petugas ke bot."""

    @bot.message_handler(commands=["masuk", "keluar", "gagal"])
    def catat_stok(message):
        if message.from_user.id not in ADMIN_IDS:
            bot.reply_to(message, "Maaf, perintah ini khusus petugas UP.")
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
