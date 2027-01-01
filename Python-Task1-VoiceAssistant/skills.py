"""Action handlers (skills) for the Voice Assistant."""

import json
import smtplib
import subprocess
import webbrowser
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from typing import Dict, Optional
from urllib.parse import quote_plus

import requests
import wikipedia

import config


def get_greeting() -> str:
    """Return a time-aware greeting."""
    hour = datetime.now().hour
    if hour < 12:
        period = "Good morning"
    elif hour < 17:
        period = "Good afternoon"
    else:
        period = "Good evening"
    return f"Hello! {period}. How can I help you today?"


def get_current_time() -> str:
    """Return formatted local time."""
    return f"The current time is {datetime.now().strftime('%I:%M %p')}."


def get_current_date() -> str:
    """Return formatted local date."""
    return f"Today's date is {datetime.now().strftime('%A, %B %d, %Y')}."


def search_web(query: str) -> str:
    """Open a web search in the default browser."""
    url = f"https://www.google.com/search?q={quote_plus(query)}"
    webbrowser.open(url)
    return f"Searching the web for '{query}'."


def get_weather(city: str) -> str:
    """Fetch live weather from OpenWeatherMap."""
    if not config.OPENWEATHER_API_KEY:
        return (
            "OpenWeatherMap API key is missing. Please add OPENWEATHER_API_KEY "
            "to your .env file."
        )

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": config.OPENWEATHER_API_KEY,
        "units": "metric",
    }
    try:
        resp = requests.get(url, params=params, timeout=8)
        data = resp.json()
        if resp.status_code != 200:
            msg = data.get("message", "Unable to fetch weather.")
            return f"Weather lookup failed for {city}: {msg}"

        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        desc = data["weather"][0]["description"]
        name = data.get("name", city)
        return (
            f"Weather in {name}: {desc}, {temp}°C "
            f"(feels like {feels_like}°C), humidity {humidity}%."
        )
    except requests.RequestException as exc:
        return f"Network error while fetching weather: {exc}"


def search_wikipedia(topic: str) -> str:
    """Fetch a short 2-sentence summary from Wikipedia."""
    try:
        wikipedia.set_lang("en")
        summary = wikipedia.summary(topic, sentences=2, auto_suggest=True)
        return summary
    except wikipedia.DisambiguationError as exc:
        options = ", ".join(exc.options[:3])
        return f"'{topic}' has multiple meanings, such as: {options}. Please be more specific."
    except wikipedia.PageError:
        return f"I couldn't find a Wikipedia page for '{topic}'."
    except Exception as exc:
        return f"Wikipedia lookup failed: {exc}"


def ask_gemini(prompt: str, history: Optional[list] = None) -> Optional[str]:
    """Ask Gemini API for a smart conversational answer when GEMINI_API_KEY is set."""
    if not config.GEMINI_API_KEY:
        return None

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-2.5-flash:generateContent"
    )
    contents = []
    for turn in (history or [])[-6:]:
        contents.append(turn)
    contents.append({"role": "user", "parts": [{"text": prompt}]})

    payload = {
        "systemInstruction": {
            "parts": [{
                "text": (
                    "You are a helpful, smart Desktop Voice Assistant. "
                    "Give clear, accurate, concise answers suitable for both reading in chat "
                    "and speaking aloud."
                )
            }]
        },
        "contents": contents,
    }
    try:
        resp = requests.post(
            url,
            params={"key": config.GEMINI_API_KEY},
            json=payload,
            timeout=15,
        )
        if resp.status_code != 200:
            return None
        data = resp.json()
        candidates = data.get("candidates", [])
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts).strip()
        return text or None
    except requests.RequestException:
        return None


def send_email(recipient: str, subject: str, body: str) -> str:
    """Send an email via SMTP using credentials from .env."""
    if not config.EMAIL_SENDER or not config.EMAIL_APP_PASSWORD:
        return (
            "Email credentials are missing. Please set EMAIL_SENDER and "
            "EMAIL_APP_PASSWORD in your .env file."
        )

    msg = EmailMessage()
    msg["From"] = config.EMAIL_SENDER
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(config.EMAIL_SENDER, config.EMAIL_APP_PASSWORD)
            server.send_message(msg)
        return f"Email sent successfully to {recipient}."
    except Exception as exc:
        return f"Failed to send email: {exc}"


def load_custom_commands(path: Optional[Path] = None) -> Dict[str, dict]:
    """Load custom commands from commands.json."""
    target = path or config.COMMANDS_FILE
    if not target.exists():
        return {}
    try:
        with open(target, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {k.lower().strip(): v for k, v in data.items() if isinstance(v, dict)}
    except Exception:
        return {}


def execute_custom_command(text: str, commands: Dict[str, dict]) -> Optional[str]:
    """Match and run a custom command from commands.json if applicable."""
    normalized = text.lower().strip(" ?!.")
    if normalized in commands:
        cmd = commands[normalized]
    else:
        # Also allow substring match for natural phrasing like "please open youtube"
        cmd = next((v for k, v in commands.items() if k in normalized), None)

    if not cmd:
        return None

    action = cmd.get("action", "reply")
    target = cmd.get("target", "")
    response = cmd.get("response", "Done.")

    if action == "url" and target:
        webbrowser.open(target)
    elif action == "app" and target:
        try:
            subprocess.Popen(target, shell=True)
        except Exception as exc:
            return f"Could not open '{target}': {exc}"

    return response
