# Desktop Voice Assistant (Flask + Chrome Web UI + NLTK)

A local Voice Assistant web application built with Python (Flask) and HTML/CSS/JavaScript, opening automatically in Google Chrome at `http://127.0.0.1:5000`. It features a dark-theme chat interface, microphone input (`speech_recognition`), spoken replies (`pyttsx3`), NLTK-based natural language intent recognition, and extensible custom commands.

## Features

- **Local Web UI in Chrome**: Runs strictly on `127.0.0.1:5000` with `debug=False` and opens Chrome automatically on startup.
- **Voice & Text Input**: Click **Speak** to use your laptop's microphone (`speech_recognition`), or type in the input box and click **Send** as a backup.
- **Spoken Replies**: Replies aloud using `pyttsx3` on a dedicated background thread so the server/UI stays responsive.
- **Natural Language Intent Recognition**: Uses `nltk` (tokenization, stopword removal, stemming) + cosine similarity to understand natural sentences, not just exact keywords.
- **Built-in Skills**:
  - Time-aware greeting (`Hello`, `Good morning`, etc.) and small talk
  - Current time and date
  - Web search in your browser
  - Live weather via OpenWeatherMap
  - General knowledge summaries via Wikipedia
  - Send emails via `smtplib` with **explicit confirmation** before sending
  - Timed reminders with an **on-page alert banner** and **audible sound** (browser chime + `pyttsx3` / `winsound`)
  - Custom commands via `commands.json`
- **Fallback Handling**: Asks you to repeat if speech is not understood.

## Project Structure

```text
OIBSIP/Python-Task1-VoiceAssistant/
├── .env                # Your local secrets (ignored by git)
├── .env.example        # Template for required environment variables
├── .gitignore          # Excludes .env and Python cache files
├── commands.json       # User-defined custom commands
├── config.py           # Loads .env settings and file paths
├── intent_engine.py    # NLTK intent recognizer and entity extractors
├── speech_io.py        # Microphone input (speech_recognition) and TTS (pyttsx3)
├── skills.py           # Weather, Wikipedia, web search, email, time/date, custom commands
├── assistant.py        # Core coordinator and multi-turn email confirmation flow
├── app.py              # Flask backend routes (/, /api/chat, /api/listen, /api/speak, /api/alert)
├── main.py             # Starts Flask on 127.0.0.1:5000 (debug=False) and opens Chrome
├── templates/
│   └── index.html      # Dark-theme chat UI markup
├── static/
│   ├── style.css       # Dark-theme styling and reminder banner
│   └── app.js          # Async fetch calls, status updates, reminder timer & sound
├── requirements.txt    # Python dependencies
├── tests/
│   └── test_assistant.py
└── README.md
```

## Setup Steps

1. **Navigate to the project folder:**
   ```powershell
   cd "OIBSIP\Python-Task1-VoiceAssistant"
   ```

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Fill in `.env` (see `.env.example` for the template):
   - `OPENWEATHER_API_KEY`: Free API key from [OpenWeatherMap](https://openweathermap.org/api)
   - `GEMINI_API_KEY`: Optional free API key from [Google AI Studio](https://aistudio.google.com/apikey) for smart conversational answers to any open-ended question
   - `EMAIL_SENDER`: Your test email address
   - `EMAIL_APP_PASSWORD`: A 16-character App Password (for Gmail, generate one in Google Account Security; never use your main password)
   - `SMTP_SERVER` / `SMTP_PORT`: Defaults to `smtp.gmail.com` and `587`

4. **Run the web app:**
   ```powershell
   python main.py
   ```
   This starts the Flask server at `http://127.0.0.1:5000` and opens Chrome automatically.

5. **Run automated tests:**
   ```powershell
   python -m unittest discover -s tests -v
   ```

## Privacy & Data Processing

This application runs locally on `127.0.0.1` and processes data as follows:

- **Microphone Audio (`speech_recognition`)**: When you click **Speak**, audio is recorded temporarily in memory and sent to Google's Web Speech API (`recognize_google`) for speech-to-text transcription. Audio is not saved to disk by this app.
- **NLTK Intent Recognition, Time/Date, Reminders, `commands.json`, and TTS (`pyttsx3`)**: Processed **100% locally** on your laptop; no data leaves your machine.
- **Weather Queries**: The requested city name and your `OPENWEATHER_API_KEY` are sent to the OpenWeatherMap API (`api.openweathermap.org`).
- **Smart AI Answers (Optional)**: If `GEMINI_API_KEY` is set in `.env`, open-ended conversational questions (not handled by local commands) and recent chat turns are sent to Google's Gemini API (`generativelanguage.googleapis.com`).
- **General Knowledge Queries**: The extracted topic is sent to the Wikipedia API (`wikipedia.org`).
- **Web Searches**: Your search query is opened in your browser on `google.com`.
- **Sending Emails**: Your `EMAIL_SENDER`, `EMAIL_APP_PASSWORD`, recipient address, subject, and message body are sent to your configured SMTP server (`SMTP_SERVER`:`SMTP_PORT`) **only after** you explicitly confirm with `yes`.
