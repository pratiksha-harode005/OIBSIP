"""Configuration loader for the Voice Assistant."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory of this project
BASE_DIR = Path(__file__).resolve().parent

# Load secrets from .env if present
load_dotenv(BASE_DIR / ".env")

# OpenWeatherMap settings
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()

# Optional Gemini API key for smart conversational answers
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# Email / SMTP settings
EMAIL_SENDER = os.getenv("EMAIL_SENDER", "").strip()
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD", "").strip()
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com").strip()
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

# Custom commands file
COMMANDS_FILE = BASE_DIR / "commands.json"
