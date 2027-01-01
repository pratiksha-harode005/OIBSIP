"""Flask backend for the local Voice Assistant web app."""

from flask import Flask, jsonify, render_template, request

from assistant import VoiceAssistant
from speech_io import SpeechIO


def create_app(assistant: VoiceAssistant | None = None, speech_io: SpeechIO | None = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    bot = assistant or VoiceAssistant()
    io = speech_io or SpeechIO()

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/chat")
    def chat():
        data = request.get_json(silent=True) or {}
        message = str(data.get("message", "")).strip()
        reply = bot.handle_input(message)
        return jsonify({
            "reply": reply.text,
            "reminder_seconds": reply.reminder_seconds,
            "reminder_message": reply.reminder_message,
            "should_exit": reply.should_exit,
        })

    @app.post("/api/listen")
    def listen():
        success, text = io.listen()
        return jsonify({"success": success, "text": text})

    @app.post("/api/speak")
    def speak():
        data = request.get_json(silent=True) or {}
        text = str(data.get("text", "")).strip()
        if text:
            io.speak(text)
        return jsonify({"ok": True})

    @app.post("/api/alert")
    def alert():
        data = request.get_json(silent=True) or {}
        message = str(data.get("message", "Reminder")).strip()
        io.play_alert_sound()
        io.speak(f"Reminder: {message}")
        return jsonify({"ok": True})

    return app
