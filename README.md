# Bot-UP

Bot Telegram untuk layanan pelanggan otomatis dan pengelolaan stok sederhana bagi UMKM.
Proyek Gamelab Indonesia: Otomasi Bot Layanan Pelanggan UMKM.

**Mitra:** Unit Produksi SMKIT Ihsanul Fikri

## Teknologi

- Python 3
- [pyTelegramBotAPI](https://github.com/eternnoir/pyTelegramBotAPI)
- [python-dotenv](https://github.com/theskumar/python-dotenv)

## Struktur folder

```
Bot-UP/
├── src/               Kode program
├── docs/              Dokumen PDF dan gambar
├── .env.example       Contoh isi .env
├── requirements.txt   Daftar library
└── README.md
```

## Instalasi (Windows PowerShell)

```powershell
git clone https://github.com/muaffa-hub/Bot-UP.git
cd Bot-UP
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Isi `TELEGRAM_BOT_TOKEN` di `.env` dengan token dari [@BotFather](https://t.me/BotFather).
File `.env` tidak boleh di-commit.

## Menjalankan bot

```powershell
python src/bot.py
```

Database `bot_up.db` dibuat otomatis saat bot pertama kali dijalankan.

## Alur kerja Git

1. Jangan commit langsung ke `main`.
2. Buat branch per fitur, misalnya `feature/stok` atau `feature/chat`.
3. Gabungkan ke `main` lewat Pull Request yang sudah di-review.
