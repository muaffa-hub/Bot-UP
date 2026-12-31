"""Titik awal Bot-UP. Jalankan dengan: python src/bot.py"""

import telebot

import petugas
from config import TOKEN
from database import siapkan_database

bot = telebot.TeleBot(TOKEN)

DAFTAR_PERINTAH = (
    "/layanan - daftar layanan\n"
    "/harga - daftar harga\n"
    "/stok - cek stok barang\n"
    "/jam - jam buka"
)


@bot.message_handler(commands=["start"])
def kirim_sapaan(message):
    bot.reply_to(message, f"Halo! Saya bot Unit Produksi.\n\n{DAFTAR_PERINTAH}")


petugas.daftarkan(bot)


# Harus tetap paling bawah: menangkap semua pesan yang tidak cocok dengan handler di atasnya
@bot.message_handler(func=lambda message: True)
def perintah_tidak_dikenal(message):
    bot.reply_to(message, f"Perintah tidak dikenal. Coba salah satu ini:\n\n{DAFTAR_PERINTAH}")


if __name__ == "__main__":
    siapkan_database()
    print("Bot berjalan. Tekan Ctrl+C untuk berhenti.")
    bot.infinity_polling()
