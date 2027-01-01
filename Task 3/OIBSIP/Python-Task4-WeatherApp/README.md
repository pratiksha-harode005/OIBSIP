# Weather App (PyQt5 + OpenWeatherMap)

A desktop Weather Application built with Python, **PyQt5**, **requests**, and **Pillow** using the free OpenWeatherMap API.

## Features

- **City & ZIP Code Search**: Search by city name (e.g., `Mumbai`, `London,UK`) or ZIP/PIN code (default country `IN`, e.g., `400001`, or `10001,US`). Supports both the **Get Weather** button and pressing **Enter**.
- **Current Weather**: Displays temperature, humidity, weather condition, wind speed, and weather icon.
- **Celsius / Fahrenheit Toggle**: Instant switching between `°C` (`m/s` wind) and `°F` (`mph` wind).
- **Next ~6 Hours & 5-Day Forecast**: Uses the free OpenWeatherMap `/forecast` endpoint (3-hour intervals). Upcoming 3-hour steps are labeled with their actual local timestamps, and the 5-day forecast shows daily High/Low temperatures and conditions with icons.
- **Use My Location**: Optional button using `ipinfo.io` to detect your approximate city/coordinates and fetch local weather.
- **Non-Blocking UI & Inline Errors**: Network requests run in background `QThread` workers with a loading banner so the window never freezes. Empty inputs, invalid API keys, city-not-found, timeouts, and offline errors are shown cleanly inside the window.
- **Dark Theme**: Rounded cards, large temperature display, and responsive scrollable layout.

## Project Structure

```text
OIBSIP/Python-Task4-WeatherApp/
├── main.py            # Application entry point
├── ui.py              # PyQt5 dark-theme UI and background QThread workers
├── weather_api.py     # OpenWeatherMap & ipinfo.io API client
├── requirements.txt   # Python dependencies
├── .env.example       # Template for your API key
├── .gitignore         # Ignores .env and cache files
└── README.md          # Setup and usage instructions
```

## API Key Setup

1. Create a free account at [OpenWeatherMap](https://openweathermap.org/api) and generate an API key.
2. In `OIBSIP/Python-Task4-WeatherApp/`, copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   *(On Windows PowerShell: `Copy-Item .env.example .env`)*
3. Open `.env` and replace the placeholder with your real key:
   ```env
   OPENWEATHER_API_KEY=your_actual_api_key_here
   ```
   > Never commit `.env` to Git; it is already listed in `.gitignore`.

## How to Run

1. Navigate to the project folder:
   ```bash
   cd OIBSIP/Python-Task4-WeatherApp
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   python main.py
   ```
