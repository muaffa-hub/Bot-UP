"""Membaca pengaturan rahasia dari file .env."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("TELEGRAM_BOT_TOKEN belum diisi di file .env")

# "123, 456" di .env menjadi {123, 456}
try:
    ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()}
except ValueError:
    raise SystemExit("ADMIN_IDS di .env harus berupa angka, pisahkan dengan koma")
