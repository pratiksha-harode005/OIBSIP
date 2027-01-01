"""PyQt5 dark-theme UI and background worker threads for the Weather App."""

import io
from typing import Any, Dict, List, Optional

from PIL import Image
from PyQt5.QtCore import QObject, Qt, QThread, pyqtSignal
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from weather_api import (
    WeatherAPIError,
    fetch_weather_by_coords,
    fetch_weather_by_query,
    get_location_from_ip,
)


def bytes_to_pixmap(image_bytes: Optional[bytes], size: int) -> QPixmap:
    """Resize PNG icon bytes with Pillow and convert to QPixmap."""
    if not image_bytes:
        return QPixmap()
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        img = img.resize((size, size), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        pixmap = QPixmap()
        pixmap.loadFromData(buf.getvalue(), "PNG")
        return pixmap
    except Exception:
        return QPixmap()


def format_temp(temp_c: float, unit: str) -> str:
    """Format a Celsius temperature into °C or °F."""
    if unit == "F":
        val = (temp_c * 9.0 / 5.0) + 32.0
        return f"{round(val)}°F"
    return f"{round(temp_c)}°C"


def format_wind(wind_ms: float, unit: str) -> str:
    """Format wind speed as m/s (metric) or mph (imperial)."""
    if unit == "F":
        mph = wind_ms * 2.23694
        return f"{mph:.1f} mph"
    return f"{wind_ms:.1f} m/s"


class WeatherWorker(QObject):
    """Background worker to fetch weather data without freezing the GUI."""

    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(
        self,
        query: Optional[str] = None,
        coords: Optional[tuple] = None,
    ) -> None:
        super().__init__()
        self.query = query
        self.coords = coords

    def run(self) -> None:
        """Execute the API call in a worker thread."""
        try:
            if self.coords is not None:
                data = fetch_weather_by_coords(self.coords[0], self.coords[1])
            else:
                data = fetch_weather_by_query(self.query or "")
            self.finished.emit(data)
        except WeatherAPIError as exc:
            self.error.emit(str(exc))
        except Exception as exc:
            self.error.emit(f"Unexpected error: {exc}")


class LocationWorker(QObject):
    """Background worker to detect user location via ipinfo.io."""

    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def run(self) -> None:
        """Fetch approximate location in a worker thread."""
        try:
            location = get_location_from_ip()
            self.finished.emit(location)
        except WeatherAPIError as exc:
            self.error.emit(str(exc))
        except Exception as exc:
            self.error.emit(f"Location error: {exc}")


class ForecastCard(QFrame):
    """Small rounded card used for 3-hour steps and 5-day forecast items."""

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("ForecastCard")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.setMinimumWidth(115)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 12, 10, 12)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignCenter)

        self.title_label = QLabel("--")
        self.title_label.setObjectName("CardTitle")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setWordWrap(True)

        self.icon_label = QLabel()
        self.icon_label.setFixedSize(48, 48)
        self.icon_label.setAlignment(Qt.AlignCenter)

        self.temp_label = QLabel("--")
        self.temp_label.setObjectName("CardTemp")
        self.temp_label.setAlignment(Qt.AlignCenter)

        self.desc_label = QLabel("--")
        self.desc_label.setObjectName("CardDesc")
        self.desc_label.setAlignment(Qt.AlignCenter)
        self.desc_label.setWordWrap(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.icon_label, alignment=Qt.AlignCenter)
        layout.addWidget(self.temp_label)
        layout.addWidget(self.desc_label)


class WeatherWindow(QMainWindow):
    """Main application window for the PyQt5 Weather App."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Weather App")
        self.setMinimumSize(760, 640)
        self.resize(880, 740)

        self.current_unit = "C"
        self.weather_data: Optional[Dict[str, Any]] = None
        self._active_threads: List[QThread] = []
        self._active_workers: List[QObject] = []

        self._build_ui()
        self._apply_styles()

    def _build_ui(self) -> None:
        """Create and arrange all widgets inside a scrollable dark layout."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        self.setCentralWidget(scroll)

        container = QWidget()
        container.setObjectName("MainContainer")
        scroll.setWidget(container)

        root = QVBoxLayout(container)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(16)

        # --- Top Bar: Search + Buttons + Unit Toggle ---
        top_bar = QHBoxLayout()
        top_bar.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText(
            "Enter city name or ZIP code (default country: IN)..."
        )
        self.search_input.returnPressed.connect(self.on_search_clicked)

        self.search_btn = QPushButton("Get Weather")
        self.search_btn.setObjectName("PrimaryButton")
        self.search_btn.setCursor(Qt.PointingHandCursor)
        self.search_btn.clicked.connect(self.on_search_clicked)

        self.location_btn = QPushButton("Use My Location")
        self.location_btn.setObjectName("SecondaryButton")
        self.location_btn.setCursor(Qt.PointingHandCursor)
        self.location_btn.clicked.connect(self.on_location_clicked)

        # Segmented Celsius / Fahrenheit toggle
        unit_box = QHBoxLayout()
        unit_box.setSpacing(0)
        self.c_btn = QPushButton("°C")
        self.c_btn.setObjectName("UnitLeft")
        self.c_btn.setCheckable(True)
        self.c_btn.setChecked(True)
        self.c_btn.setCursor(Qt.PointingHandCursor)
        self.c_btn.clicked.connect(lambda: self.set_unit("C"))

        self.f_btn = QPushButton("°F")
        self.f_btn.setObjectName("UnitRight")
        self.f_btn.setCheckable(True)
        self.f_btn.setChecked(False)
        self.f_btn.setCursor(Qt.PointingHandCursor)
        self.f_btn.clicked.connect(lambda: self.set_unit("F"))

        unit_box.addWidget(self.c_btn)
        unit_box.addWidget(self.f_btn)

        top_bar.addWidget(self.search_input, stretch=1)
        top_bar.addWidget(self.search_btn)
        top_bar.addWidget(self.location_btn)
        top_bar.addLayout(unit_box)
        root.addLayout(top_bar)

        # --- Status / Loading & Error Banners ---
        self.loading_label = QLabel("")
        self.loading_label.setObjectName("LoadingBanner")
        self.loading_label.setAlignment(Qt.AlignCenter)
        self.loading_label.hide()
        root.addWidget(self.loading_label)

        self.error_label = QLabel("")
        self.error_label.setObjectName("ErrorBanner")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        root.addWidget(self.error_label)

        # --- Current Weather Card ---
        self.current_card = QFrame()
        self.current_card.setObjectName("CurrentCard")
        current_layout = QHBoxLayout(self.current_card)
        current_layout.setContentsMargins(24, 20, 24, 20)
        current_layout.setSpacing(20)

        # Left side: City, condition, large temperature
        left_col = QVBoxLayout()
        left_col.setSpacing(4)

        self.city_label = QLabel("Search for a city or ZIP code")
        self.city_label.setObjectName("CityLabel")
        self.city_label.setWordWrap(True)

        self.condition_label = QLabel("Current weather details will appear here")
        self.condition_label.setObjectName("ConditionLabel")
        self.condition_label.setWordWrap(True)

        self.temp_label = QLabel("--°C")
        self.temp_label.setObjectName("TempLabel")

        left_col.addWidget(self.city_label)
        left_col.addWidget(self.condition_label)
        left_col.addWidget(self.temp_label)

        # Center: Weather icon
        self.current_icon = QLabel()
        self.current_icon.setFixedSize(96, 96)
        self.current_icon.setAlignment(Qt.AlignCenter)

        # Right side: Humidity & Wind pills
        right_col = QVBoxLayout()
        right_col.setSpacing(10)
        right_col.setAlignment(Qt.AlignVCenter | Qt.AlignRight)

        self.humidity_label = QLabel("Humidity: --%")
        self.humidity_label.setObjectName("MetricPill")
        self.humidity_label.setAlignment(Qt.AlignCenter)

        self.wind_label = QLabel("Wind: -- m/s")
        self.wind_label.setObjectName("MetricPill")
        self.wind_label.setAlignment(Qt.AlignCenter)

        right_col.addWidget(self.humidity_label)
        right_col.addWidget(self.wind_label)

        current_layout.addLayout(left_col, stretch=2)
        current_layout.addWidget(self.current_icon, alignment=Qt.AlignCenter)
        current_layout.addLayout(right_col, stretch=1)
        root.addWidget(self.current_card)

        # --- Next ~6 Hours (3-Hour Steps) ---
        hourly_header = QLabel("Next ~6 Hours (3-Hour Steps)")
        hourly_header.setObjectName("SectionHeader")
        root.addWidget(hourly_header)

        self.hourly_row = QHBoxLayout()
        self.hourly_row.setSpacing(12)
        self.hourly_cards: List[ForecastCard] = []
        for _ in range(3):
            card = ForecastCard()
            self.hourly_cards.append(card)
            self.hourly_row.addWidget(card)
        root.addLayout(self.hourly_row)

        # --- Next 5 Days Forecast ---
        daily_header = QLabel("Next 5 Days Forecast")
        daily_header.setObjectName("SectionHeader")
        root.addWidget(daily_header)

        self.daily_row = QHBoxLayout()
        self.daily_row.setSpacing(12)
        self.daily_cards: List[ForecastCard] = []
        for _ in range(5):
            card = ForecastCard()
            self.daily_cards.append(card)
            self.daily_row.addWidget(card)
        root.addLayout(self.daily_row)

        root.addStretch(1)

    def _apply_styles(self) -> None:
        """Apply a clean dark theme with rounded cards."""
        self.setStyleSheet(
            """
            QWidget#MainContainer, QScrollArea {
                background-color: #0f172a;
                color: #f8fafc;
                font-family: "Segoe UI", Arial, sans-serif;
            }
            QLineEdit#SearchInput {
                background-color: #1e293b;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 14px;
            }
            QLineEdit#SearchInput:focus {
                border: 1px solid #38bdf8;
            }
            QPushButton#PrimaryButton {
                background-color: #0284c7;
                color: #ffffff;
                border: none;
                border-radius: 10px;
                padding: 10px 18px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton#PrimaryButton:hover {
                background-color: #0369a1;
            }
            QPushButton#PrimaryButton:disabled {
                background-color: #334155;
                color: #94a3b8;
            }
            QPushButton#SecondaryButton {
                background-color: #1e293b;
                color: #e2e8f0;
                border: 1px solid #334155;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton#SecondaryButton:hover {
                background-color: #334155;
            }
            QPushButton#SecondaryButton:disabled {
                color: #64748b;
            }
            QPushButton#UnitLeft, QPushButton#UnitRight {
                background-color: #1e293b;
                color: #94a3b8;
                border: 1px solid #334155;
                padding: 10px 14px;
                font-size: 13px;
                font-weight: 700;
            }
            QPushButton#UnitLeft {
                border-top-left-radius: 10px;
                border-bottom-left-radius: 10px;
            }
            QPushButton#UnitRight {
                border-top-right-radius: 10px;
                border-bottom-right-radius: 10px;
                border-left: none;
            }
            QPushButton#UnitLeft:checked, QPushButton#UnitRight:checked {
                background-color: #38bdf8;
                color: #0f172a;
                border-color: #38bdf8;
            }
            QLabel#LoadingBanner {
                background-color: #172554;
                color: #93c5fd;
                border: 1px solid #1d4ed8;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 13px;
                font-weight: 600;
            }
            QLabel#ErrorBanner {
                background-color: #450a0a;
                color: #fecaca;
                border: 1px solid #dc2626;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 13px;
                font-weight: 600;
            }
            QFrame#CurrentCard {
                background-color: #1e293b;
                border: 1px solid #334155;
                border-radius: 16px;
            }
            QLabel#CityLabel {
                font-size: 22px;
                font-weight: 700;
                color: #f8fafc;
            }
            QLabel#ConditionLabel {
                font-size: 14px;
                color: #94a3b8;
            }
            QLabel#TempLabel {
                font-size: 52px;
                font-weight: 800;
                color: #38bdf8;
                margin-top: 4px;
            }
            QLabel#MetricPill {
                background-color: #0f172a;
                border: 1px solid #334155;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 13px;
                font-weight: 600;
                color: #e2e8f0;
                min-width: 135px;
            }
            QLabel#SectionHeader {
                font-size: 15px;
                font-weight: 700;
                color: #cbd5e1;
                margin-top: 4px;
            }
            QFrame#ForecastCard {
                background-color: #1e293b;
                border: 1px solid #334155;
                border-radius: 14px;
            }
            QLabel#CardTitle {
                font-size: 12px;
                font-weight: 700;
                color: #94a3b8;
            }
            QLabel#CardTemp {
                font-size: 15px;
                font-weight: 700;
                color: #f8fafc;
            }
            QLabel#CardDesc {
                font-size: 11px;
                color: #cbd5e1;
            }
            """
        )

    def set_unit(self, unit: str) -> None:
        """Switch between Celsius ('C') and Fahrenheit ('F') and refresh UI."""
        self.current_unit = unit
        self.c_btn.setChecked(unit == "C")
        self.f_btn.setChecked(unit == "F")
        if self.weather_data is not None:
            self._render_weather(self.weather_data)

    def show_error(self, message: str) -> None:
        """Display an error message inside the window."""
        self.loading_label.hide()
        self.error_label.setText(message)
        self.error_label.show()

    def set_loading(self, loading: bool, message: str = "") -> None:
        """Toggle loading state and disable action buttons during network calls."""
        self.search_btn.setDisabled(loading)
        self.location_btn.setDisabled(loading)
        self.search_input.setDisabled(loading)
        if loading:
            self.error_label.hide()
            self.loading_label.setText(message)
            self.loading_label.show()
        else:
            self.loading_label.hide()

    def on_search_clicked(self) -> None:
        """Validate input and start a background weather fetch."""
        query = self.search_input.text().strip()
        if not query:
            self.show_error("Please enter a city name or ZIP code.")
            return
        self._start_weather_worker(query=query)

    def on_location_clicked(self) -> None:
        """Detect location via ipinfo.io in a background thread."""
        self.set_loading(True, "Detecting your location...")

        thread = QThread()
        worker = LocationWorker()
        worker.moveToThread(thread)

        thread.started.connect(worker.run)
        worker.finished.connect(self._on_location_success)
        worker.error.connect(self._on_worker_error)
        worker.finished.connect(thread.quit)
        worker.error.connect(thread.quit)
        thread.finished.connect(lambda: self._cleanup_thread(thread, worker))

        self._active_threads.append(thread)
        self._active_workers.append(worker)
        thread.start()

    def _on_location_success(self, location: Dict[str, Any]) -> None:
        """Use detected coordinates or city to fetch weather."""
        city = location.get("city", "")
        if city:
            self.search_input.setText(city)

        lat = location.get("lat")
        lon = location.get("lon")
        if lat is not None and lon is not None:
            self._start_weather_worker(coords=(lat, lon))
        elif city:
            self._start_weather_worker(query=city)
        else:
            self.set_loading(False)
            self.show_error("Could not determine your location.")

    def _start_weather_worker(
        self,
        query: Optional[str] = None,
        coords: Optional[tuple] = None,
    ) -> None:
        """Start a background WeatherWorker thread."""
        self.set_loading(True, "Fetching weather data...")

        thread = QThread()
        worker = WeatherWorker(query=query, coords=coords)
        worker.moveToThread(thread)

        thread.started.connect(worker.run)
        worker.finished.connect(self._on_weather_success)
        worker.error.connect(self._on_worker_error)
        worker.finished.connect(thread.quit)
        worker.error.connect(thread.quit)
        thread.finished.connect(lambda: self._cleanup_thread(thread, worker))

        self._active_threads.append(thread)
        self._active_workers.append(worker)
        thread.start()

    def _on_weather_success(self, data: Dict[str, Any]) -> None:
        """Handle fetched weather payload and update UI."""
        self.set_loading(False)
        self.error_label.hide()
        self.weather_data = data
        self._render_weather(data)

    def _on_worker_error(self, message: str) -> None:
        """Handle worker errors by displaying them inside the window."""
        self.set_loading(False)
        self.show_error(message)

    def _cleanup_thread(self, thread: QThread, worker: QObject) -> None:
        """Release references to finished QThread and worker objects."""
        if thread in self._active_threads:
            self._active_threads.remove(thread)
        if worker in self._active_workers:
            self._active_workers.remove(worker)
        worker.deleteLater()
        thread.deleteLater()

    def _render_weather(self, data: Dict[str, Any]) -> None:
        """Populate current weather, 3-hour steps, and 5-day forecast cards."""
        current = data["current"]
        icons = data.get("icons", {})
        unit = self.current_unit

        city_text = current["city"]
        if current["country"]:
            city_text = f"{city_text}, {current['country']}"

        self.city_label.setText(city_text)
        self.condition_label.setText(current["condition"])
        self.temp_label.setText(format_temp(current["temp_c"], unit))
        self.humidity_label.setText(f"Humidity: {current['humidity']}%")
        self.wind_label.setText(f"Wind: {format_wind(current['wind_ms'], unit)}")

        icon_bytes = icons.get(current["icon_code"])
        self.current_icon.setPixmap(bytes_to_pixmap(icon_bytes, 88))

        # Populate 3-hour step cards
        hourly_steps = data.get("hourly_steps", [])
        for idx, card in enumerate(self.hourly_cards):
            if idx < len(hourly_steps):
                item = hourly_steps[idx]
                card.show()
                card.title_label.setText(item["time_label"])
                card.temp_label.setText(format_temp(item["temp_c"], unit))
                card.desc_label.setText(item["condition"])
                card.icon_label.setPixmap(
                    bytes_to_pixmap(icons.get(item["icon_code"]), 44)
                )
            else:
                card.hide()

        # Populate 5-day forecast cards
        daily_forecast = data.get("daily_forecast", [])
        for idx, card in enumerate(self.daily_cards):
            if idx < len(daily_forecast):
                item = daily_forecast[idx]
                card.show()
                card.title_label.setText(item["day_label"])
                high = format_temp(item["temp_max_c"], unit)
                low = format_temp(item["temp_min_c"], unit)
                card.temp_label.setText(f"{high} / {low}")
                card.desc_label.setText(item["condition"])
                card.icon_label.setPixmap(
                    bytes_to_pixmap(icons.get(item["icon_code"]), 44)
                )
            else:
                card.hide()

    def closeEvent(self, event: Any) -> None:
        """Ensure background threads finish cleanly when closing the window."""
        for thread in list(self._active_threads):
            if thread.isRunning():
                thread.quit()
                thread.wait(2000)
        super().closeEvent(event)
