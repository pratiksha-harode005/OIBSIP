"""API client for OpenWeatherMap weather/forecast and ipinfo.io geolocation."""

from datetime import datetime, timedelta, timezone
import os
import re
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OPENWEATHER_CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
OPENWEATHER_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
OPENWEATHER_ICON_URL = "https://openweathermap.org/img/wn/{icon}@2x.png"
IPINFO_URL = "https://ipinfo.io/json"
REQUEST_TIMEOUT = 10

# Simple in-memory cache so duplicate forecast icons are not downloaded twice
_ICON_CACHE: Dict[str, bytes] = {}


class WeatherAPIError(Exception):
    """User-friendly error raised when a weather or location request fails."""


def get_api_key() -> str:
    """Load the OpenWeatherMap API key from the .env file or environment."""
    load_dotenv(dotenv_path=os.path.join(BASE_DIR, ".env"), override=True)
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()
    if not api_key or api_key == "your_openweathermap_api_key_here":
        raise WeatherAPIError(
            "API key not found. Add OPENWEATHER_API_KEY to your .env file."
        )
    return api_key


def build_location_params(query: str) -> Dict[str, str]:
    """Convert user input into OpenWeatherMap query params (city or ZIP, default IN)."""
    cleaned = query.strip()
    if not cleaned:
        raise WeatherAPIError("Please enter a city name or ZIP code.")

    # Match pure digits (e.g. 400001) -> default to India (IN)
    if re.fullmatch(r"\d{4,10}", cleaned):
        return {"zip": f"{cleaned},IN"}

    # Match digits with explicit 2-letter country code (e.g. 10001,US)
    zip_match = re.fullmatch(r"(\d{4,10})\s*,\s*([A-Za-z]{2})", cleaned)
    if zip_match:
        zip_code, country_code = zip_match.groups()
        return {"zip": f"{zip_code},{country_code.upper()}"}

    return {"q": cleaned}


def _request_json(url: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Perform a GET request and map network/HTTP failures to WeatherAPIError."""
    try:
        response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    except requests.Timeout as exc:
        raise WeatherAPIError("Request timed out. Please try again.") from exc
    except requests.ConnectionError as exc:
        raise WeatherAPIError(
            "No internet connection. Check your network and try again."
        ) from exc
    except requests.RequestException as exc:
        raise WeatherAPIError(f"Network error: {exc}") from exc

    if response.status_code == 401:
        raise WeatherAPIError(
            "Invalid API key. Please check OPENWEATHER_API_KEY in .env."
        )
    if response.status_code == 404:
        raise WeatherAPIError(
            "City or ZIP code not found. Please check your input."
        )
    if response.status_code != 200:
        detail = ""
        try:
            detail = response.json().get("message", "")
        except ValueError:
            detail = response.text[:120]
        raise WeatherAPIError(
            f"Weather service error ({response.status_code}): {detail}".strip()
        )

    try:
        return response.json()
    except ValueError as exc:
        raise WeatherAPIError("Received invalid data from the server.") from exc


def fetch_icon_bytes(icon_code: str) -> Optional[bytes]:
    """Download an OpenWeatherMap weather icon as PNG bytes (cached)."""
    if not icon_code:
        return None
    if icon_code in _ICON_CACHE:
        return _ICON_CACHE[icon_code]

    try:
        response = requests.get(
            OPENWEATHER_ICON_URL.format(icon=icon_code),
            timeout=REQUEST_TIMEOUT,
        )
        if response.status_code == 200 and response.content:
            _ICON_CACHE[icon_code] = response.content
            return response.content
    except requests.RequestException:
        return None
    return None


def _to_local_dt(unix_ts: int, tz_offset_sec: int) -> datetime:
    """Convert a UTC timestamp to the city's local naive datetime."""
    return datetime.fromtimestamp(unix_ts, tz=timezone.utc) + timedelta(
        seconds=tz_offset_sec
    )


def _parse_current_weather(data: Dict[str, Any]) -> Dict[str, Any]:
    """Extract current weather fields from /weather response."""
    weather_info = (data.get("weather") or [{}])[0]
    main_info = data.get("main") or {}
    wind_info = data.get("wind") or {}
    sys_info = data.get("sys") or {}

    return {
        "city": data.get("name", "Unknown"),
        "country": sys_info.get("country", ""),
        "temp_c": float(main_info.get("temp", 0.0)),
        "feels_like_c": float(main_info.get("feels_like", 0.0)),
        "humidity": int(main_info.get("humidity", 0)),
        "wind_ms": float(wind_info.get("speed", 0.0)),
        "condition": str(weather_info.get("description", "N/A")).title(),
        "icon_code": str(weather_info.get("icon", "")),
        "timezone_offset": int(data.get("timezone", 0)),
    }


def _parse_forecast(data: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
    """Parse /forecast (3-hour steps) into next ~6h steps and next 5 daily summaries."""
    items = data.get("list") or []
    city_info = data.get("city") or {}
    tz_offset = int(city_info.get("timezone", 0))

    # Next ~6 hours: first 3 entries from /forecast (exact 3-hour steps, no invented values)
    hourly_steps: List[Dict[str, Any]] = []
    for entry in items[:3]:
        local_dt = _to_local_dt(int(entry["dt"]), tz_offset)
        weather_info = (entry.get("weather") or [{}])[0]
        main_info = entry.get("main") or {}
        hourly_steps.append(
            {
                "time_label": local_dt.strftime("%I:%M %p").lstrip("0"),
                "temp_c": float(main_info.get("temp", 0.0)),
                "condition": str(weather_info.get("description", "N/A")).title(),
                "icon_code": str(weather_info.get("icon", "")),
            }
        )

    # Group all 3-hour entries by local calendar date for the 5-day summary
    grouped_by_date: Dict[Any, List[Dict[str, Any]]] = {}
    for entry in items:
        local_dt = _to_local_dt(int(entry["dt"]), tz_offset)
        grouped_by_date.setdefault(local_dt.date(), []).append(
            {"dt": local_dt, "entry": entry}
        )

    today_local = (
        datetime.now(timezone.utc) + timedelta(seconds=tz_offset)
    ).date()
    all_dates = sorted(grouped_by_date.keys())
    future_dates = [d for d in all_dates if d > today_local]
    selected_dates = future_dates[:5] if len(future_dates) >= 5 else all_dates[:5]

    daily_forecast: List[Dict[str, Any]] = []
    for day_date in selected_dates:
        slots = grouped_by_date[day_date]
        temps_min = [
            float(s["entry"]["main"].get("temp_min", s["entry"]["main"]["temp"]))
            for s in slots
        ]
        temps_max = [
            float(s["entry"]["main"].get("temp_max", s["entry"]["main"]["temp"]))
            for s in slots
        ]
        # Pick the slot closest to noon (12:00) for a representative daytime icon/condition
        noon_slot = min(slots, key=lambda s: abs(s["dt"].hour - 12))
        weather_info = (noon_slot["entry"].get("weather") or [{}])[0]

        daily_forecast.append(
            {
                "day_label": day_date.strftime("%a, %b %d"),
                "temp_min_c": min(temps_min),
                "temp_max_c": max(temps_max),
                "condition": str(weather_info.get("description", "N/A")).title(),
                "icon_code": str(weather_info.get("icon", "")),
            }
        )

    return {"hourly_steps": hourly_steps, "daily_forecast": daily_forecast}


def fetch_weather_by_query(query: str) -> Dict[str, Any]:
    """Fetch current weather, forecast, and icons for a city name or ZIP code."""
    api_key = get_api_key()
    params = build_location_params(query)
    params.update({"appid": api_key, "units": "metric"})
    return _fetch_and_assemble(params)


def fetch_weather_by_coords(lat: float, lon: float) -> Dict[str, Any]:
    """Fetch current weather, forecast, and icons for latitude/longitude."""
    api_key = get_api_key()
    params = {"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}
    return _fetch_and_assemble(params)


def _fetch_and_assemble(params: Dict[str, Any]) -> Dict[str, Any]:
    """Call /weather and /forecast, parse data, and prefetch weather icons."""
    current_raw = _request_json(OPENWEATHER_CURRENT_URL, params=params)
    forecast_raw = _request_json(OPENWEATHER_FORECAST_URL, params=params)

    current = _parse_current_weather(current_raw)
    forecast = _parse_forecast(forecast_raw)

    # Prefetch all needed icon bytes in the background worker before returning to UI
    icons: Dict[str, Optional[bytes]] = {}
    needed_codes = {current["icon_code"]}
    needed_codes.update(item["icon_code"] for item in forecast["hourly_steps"])
    needed_codes.update(item["icon_code"] for item in forecast["daily_forecast"])
    for code in needed_codes:
        if code:
            icons[code] = fetch_icon_bytes(code)

    return {
        "current": current,
        "hourly_steps": forecast["hourly_steps"],
        "daily_forecast": forecast["daily_forecast"],
        "icons": icons,
    }


def get_location_from_ip() -> Dict[str, Any]:
    """Detect approximate city and coordinates using ipinfo.io."""
    data = _request_json(IPINFO_URL)
    loc = str(data.get("loc", "")).strip()
    city = str(data.get("city", "")).strip()
    country = str(data.get("country", "")).strip()

    if "," in loc:
        try:
            lat_str, lon_str = loc.split(",", 1)
            return {
                "city": city,
                "country": country,
                "lat": float(lat_str),
                "lon": float(lon_str),
            }
        except ValueError:
            pass

    if city:
        return {"city": city, "country": country, "lat": None, "lon": None}

    raise WeatherAPIError("Could not detect your location from ipinfo.io.")
