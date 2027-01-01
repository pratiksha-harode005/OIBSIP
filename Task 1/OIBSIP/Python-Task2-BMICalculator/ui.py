"""PyQt5 dashboard UI for the BMI Calculator application."""

from datetime import datetime
from typing import Dict, List, Optional

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PyQt5.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListView,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QStyle,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from PyQt5.QtCore import QPointF

from bmi import calculate_bmi, get_bmi_category, healthy_weight_range, validate_inputs
from database import BMIDatabase, DatabaseError


DARK_STYLESHEET = """
QMainWindow, QWidget#CentralWidget {
    background-color: #0F172A;
    color: #F8FAFC;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}

QFrame#Card {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 14px;
}

QLabel#TitleLabel {
    font-size: 22px;
    font-weight: 700;
    color: #F8FAFC;
}

QLabel#SubtitleLabel {
    font-size: 12px;
    color: #94A3B8;
}

QLabel#FieldLabel {
    font-size: 12px;
    font-weight: 600;
    color: #CBD5E1;
}

QLabel#SectionTitle {
    font-size: 15px;
    font-weight: 700;
    color: #F8FAFC;
}

QLabel#MutedLabel {
    font-size: 12px;
    color: #94A3B8;
}

QLineEdit, QComboBox {
    background-color: #0F172A;
    color: #F8FAFC;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 9px 12px;
    font-size: 13px;
    min-height: 20px;
}

QLineEdit:focus, QComboBox:focus {
    border: 1px solid #38BDF8;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border-left: 1px solid #334155;
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
}

QComboBox::down-arrow {
    width: 0px;
    height: 0px;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #94A3B8;
}

QComboBox QAbstractItemView {
    background-color: #1E293B;
    color: #F8FAFC;
    border: 1px solid #475569;
    border-radius: 8px;
    padding: 4px;
    outline: 0px;
    selection-background-color: #2563EB;
    selection-color: #FFFFFF;
}

QComboBox QAbstractItemView::item {
    min-height: 28px;
    padding: 4px 10px;
    border-radius: 4px;
}

QComboBox QAbstractItemView::item:hover {
    background-color: #334155;
}

QMessageBox {
    background-color: #1E293B;
    color: #F8FAFC;
}

QMessageBox QLabel {
    color: #F8FAFC;
    font-size: 13px;
}

QMessageBox QPushButton {
    background-color: #334155;
    color: #F8FAFC;
    min-width: 72px;
    padding: 7px 14px;
}

QMessageBox QPushButton:hover {
    background-color: #475569;
}

QPushButton {
    border: none;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 13px;
    font-weight: 600;
    color: #FFFFFF;
}

QPushButton#CalculateBtn {
    background-color: #2563EB;
}
QPushButton#CalculateBtn:hover {
    background-color: #3B82F6;
}
QPushButton#CalculateBtn:pressed {
    background-color: #1D4ED8;
}

QPushButton#SaveBtn {
    background-color: #16A34A;
}
QPushButton#SaveBtn:hover {
    background-color: #22C55E;
}
QPushButton#SaveBtn:pressed {
    background-color: #15803D;
}

QPushButton#ClearBtn {
    background-color: #334155;
    color: #E2E8F0;
}
QPushButton#ClearBtn:hover {
    background-color: #475569;
}
QPushButton#ClearBtn:pressed {
    background-color: #1E293B;
}

QPushButton#DeleteRowBtn {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 4px 8px;
    color: #F87171;
}
QPushButton#DeleteRowBtn:hover {
    background-color: #7F1D1D;
    border: 1px solid #EF4444;
    color: #FFFFFF;
}

QTabWidget::pane {
    border: 1px solid #334155;
    border-radius: 14px;
    background-color: #1E293B;
    top: -1px;
}

QTabBar::tab {
    background-color: #0F172A;
    color: #94A3B8;
    border: 1px solid #334155;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 8px 22px;
    margin-right: 4px;
}

QTabBar::tab:selected {
    background-color: #1E293B;
    color: #38BDF8;
    border-bottom: 2px solid #38BDF8;
}

QTabBar::tab:hover:!selected {
    background-color: #162032;
    color: #E2E8F0;
}

QTableWidget {
    background-color: #0F172A;
    alternate-background-color: #162032;
    color: #F8FAFC;
    gridline-color: #334155;
    border: 1px solid #334155;
    border-radius: 8px;
    selection-background-color: #1D4ED8;
}

QHeaderView::section {
    background-color: #1E293B;
    color: #CBD5E1;
    padding: 8px;
    border: none;
    border-bottom: 1px solid #334155;
    font-weight: 600;
}

QScrollBar:vertical, QScrollBar:horizontal {
    background: #0F172A;
    width: 10px;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
    background: #334155;
    border-radius: 5px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {
    background: #475569;
}

QScrollBar::add-line, QScrollBar::sub-line {
    width: 0px;
    height: 0px;
}
"""


class BMIScaleBar(QWidget):
    """Horizontal colour scale bar (10 to 40) with a dynamic BMI marker."""

    MIN_BMI = 10.0
    MAX_BMI = 40.0

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._bmi: Optional[float] = None
        self.setMinimumHeight(92)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_bmi(self, bmi: Optional[float]) -> None:
        """Update the marker position and repaint."""
        self._bmi = bmi
        self.update()

    def _bmi_to_x(self, bmi_val: float, left: float, width: float) -> float:
        clamped = max(self.MIN_BMI, min(self.MAX_BMI, bmi_val))
        ratio = (clamped - self.MIN_BMI) / (self.MAX_BMI - self.MIN_BMI)
        return left + ratio * width

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        margin_x = 18.0
        bar_y = 34.0
        bar_h = 18.0
        bar_w = max(40.0, self.width() - 2 * margin_x)

        # Draw the 4 BMI category zones
        segments = [
            (10.0, 18.5, QColor("#38BDF8")),  # Underweight (blue)
            (18.5, 25.0, QColor("#22C55E")),  # Normal (green)
            (25.0, 30.0, QColor("#F59E0B")),  # Overweight (orange)
            (30.0, 40.0, QColor("#EF4444")),  # Obese (red)
        ]

        for start, end, color in segments:
            x1 = self._bmi_to_x(start, margin_x, bar_w)
            x2 = self._bmi_to_x(end, margin_x, bar_w)
            painter.setPen(Qt.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(int(x1), int(bar_y), max(2, int(x2 - x1) + 1), int(bar_h), 4, 4)

        # Draw threshold tick labels below the bar
        painter.setPen(QColor("#94A3B8"))
        painter.setFont(QFont("Segoe UI", 9))
        for val in (10, 18.5, 25, 30, 40):
            tx = self._bmi_to_x(float(val), margin_x, bar_w)
            label = str(val)
            painter.drawText(int(tx - 16), int(bar_y + bar_h + 6), 32, 18, Qt.AlignCenter, label)

        # Draw active BMI marker above the bar
        if self._bmi is not None:
            mx = self._bmi_to_x(self._bmi, margin_x, bar_w)
            cat_color = QColor(get_bmi_category(self._bmi)["color"])

            # Triangle pointer
            triangle = QPolygonF(
                [
                    QPointF(mx, bar_y - 2),
                    QPointF(mx - 7, bar_y - 12),
                    QPointF(mx + 7, bar_y - 12),
                ]
            )
            painter.setPen(Qt.NoPen)
            painter.setBrush(cat_color)
            painter.drawPolygon(triangle)

            # Vertical indicator line inside bar
            painter.setPen(QPen(QColor("#0F172A"), 2))
            painter.drawLine(int(mx), int(bar_y), int(mx), int(bar_y + bar_h))

            # Marker text above triangle
            painter.setPen(QColor("#F8FAFC"))
            painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
            text_x = max(4, min(self.width() - 56, int(mx - 26)))
            painter.drawText(text_x, 2, 52, 18, Qt.AlignCenter, f"{self._bmi:.2f}")


class TrendChart(FigureCanvas):
    """Embedded matplotlib line chart showing a user's BMI over time."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        self.fig = Figure(figsize=(5, 3.6), dpi=100, facecolor="#1E293B")
        super().__init__(self.fig)
        self.setParent(parent)
        self.ax = self.fig.add_subplot(111)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.plot_records([])

    def plot_records(self, records: List[Dict], user_name: str = "") -> None:
        """Render BMI trend line chart from chronological records."""
        self.ax.clear()
        self.ax.set_facecolor("#0F172A")

        for spine in self.ax.spines.values():
            spine.set_color("#334155")

        self.ax.tick_params(colors="#94A3B8", labelsize=8)

        if not records:
            self.ax.text(
                0.5,
                0.5,
                "No saved records yet.\nCalculate and save a BMI record to view the trend.",
                ha="center",
                va="center",
                color="#94A3B8",
                fontsize=10,
                transform=self.ax.transAxes,
            )
            self.ax.set_xticks([])
            self.ax.set_yticks([])
            self.fig.tight_layout(pad=1.5)
            self.draw()
            return

        dates = []
        for rec in records:
            try:
                dt = datetime.strptime(rec["recorded_at"], "%Y-%m-%d %H:%M:%S")
                dates.append(dt.strftime("%d %b\n%H:%M"))
            except ValueError:
                dates.append(rec["recorded_at"][5:16])

        bmis = [rec["bmi"] for rec in records]
        x_vals = list(range(len(records)))

        # Reference threshold lines
        self.ax.axhline(18.5, color="#38BDF8", linestyle="--", linewidth=0.9, alpha=0.6, label="18.5")
        self.ax.axhline(25.0, color="#22C55E", linestyle="--", linewidth=0.9, alpha=0.6, label="25.0")
        self.ax.axhline(30.0, color="#EF4444", linestyle="--", linewidth=0.9, alpha=0.6, label="30.0")

        self.ax.plot(
            x_vals,
            bmis,
            color="#38BDF8",
            marker="o",
            markersize=7,
            markerfacecolor="#F8FAFC",
            markeredgecolor="#38BDF8",
            linewidth=2.2,
        )

        self.ax.set_title(
            f"BMI Over Time ({user_name})" if user_name else "BMI Over Time",
            color="#F8FAFC",
            fontsize=11,
            fontweight="bold",
            pad=10,
        )
        self.ax.set_ylabel("BMI", color="#CBD5E1", fontsize=9)
        self.ax.grid(True, linestyle=":", color="#334155", alpha=0.7)

        # Keep x-axis labels horizontal and centered
        step = max(1, len(dates) // 5)
        tick_positions = x_vals[::step]
        tick_labels = [dates[i] for i in tick_positions]
        self.ax.set_xticks(tick_positions)
        self.ax.set_xticklabels(tick_labels, rotation=0, ha="center")

        if len(x_vals) == 1:
            self.ax.set_xlim(-0.5, 0.5)
        else:
            self.ax.set_xlim(-0.3, len(x_vals) - 0.7)

        min_y = min(min(bmis) - 2, 15)
        max_y = max(max(bmis) + 2, 33)
        self.ax.set_ylim(min_y, max_y)

        self.fig.tight_layout(pad=1.4)
        self.draw()


class BMICalculatorWindow(QMainWindow):
    """Main dashboard window for the PyQt5 BMI Calculator."""

    def __init__(self, db: BMIDatabase) -> None:
        super().__init__()
        self.db = db
        self._last_result: Optional[Dict] = None

        self.setWindowTitle("BMI Calculator Dashboard")
        self.setMinimumSize(880, 560)
        self.resize(980, 620)
        self.setStyleSheet(DARK_STYLESHEET)

        self._build_ui()
        self._load_users()

    def _build_ui(self) -> None:
        central = QWidget()
        central.setObjectName("CentralWidget")
        self.setCentralWidget(central)

        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(18, 18, 18, 18)
        root_layout.setSpacing(18)

        # Left Panel: Input Card
        left_card = QFrame()
        left_card.setObjectName("Card")
        left_card.setMinimumWidth(310)
        left_card.setMaximumWidth(380)
        left_layout = QVBoxLayout(left_card)
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setSpacing(12)

        title = QLabel("BMI Calculator")
        title.setObjectName("TitleLabel")
        subtitle = QLabel("Track your Body Mass Index & history")
        subtitle.setObjectName("SubtitleLabel")
        left_layout.addWidget(title)
        left_layout.addWidget(subtitle)
        left_layout.addSpacing(6)

        # Saved user selector
        saved_label = QLabel("Select Saved User")
        saved_label.setObjectName("FieldLabel")
        self.user_combo = QComboBox()
        combo_view = QListView()
        combo_view.setUniformItemSizes(True)
        self.user_combo.setView(combo_view)
        self.user_combo.view().window().setStyleSheet(
            "background-color: #1E293B; border: 1px solid #475569;"
        )
        self.user_combo.currentIndexChanged.connect(self._on_user_selected)
        left_layout.addWidget(saved_label)
        left_layout.addWidget(self.user_combo)

        # User name input
        name_label = QLabel("User Name")
        name_label.setObjectName("FieldLabel")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Aarav")
        left_layout.addWidget(name_label)
        left_layout.addWidget(self.name_input)

        # Weight input
        weight_label = QLabel("Weight (kg)")
        weight_label.setObjectName("FieldLabel")
        self.weight_input = QLineEdit()
        self.weight_input.setPlaceholderText("e.g. 68.5")
        left_layout.addWidget(weight_label)
        left_layout.addWidget(self.weight_input)

        # Height input
        height_label = QLabel("Height (m)")
        height_label.setObjectName("FieldLabel")
        self.height_input = QLineEdit()
        self.height_input.setPlaceholderText("e.g. 1.75")
        left_layout.addWidget(height_label)
        left_layout.addWidget(self.height_input)

        # Allow pressing Enter in inputs to calculate
        self.name_input.returnPressed.connect(self.on_calculate)
        self.weight_input.returnPressed.connect(self.on_calculate)
        self.height_input.returnPressed.connect(self.on_calculate)

        # Status / validation feedback label
        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        self.status_label.setMinimumHeight(34)
        left_layout.addWidget(self.status_label)

        # Action buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.calc_btn = QPushButton("Calculate")
        self.calc_btn.setObjectName("CalculateBtn")
        self.calc_btn.setCursor(Qt.PointingHandCursor)
        self.calc_btn.clicked.connect(self.on_calculate)

        self.save_btn = QPushButton("Save Record")
        self.save_btn.setObjectName("SaveBtn")
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.clicked.connect(self.on_save_record)

        btn_row.addWidget(self.calc_btn)
        btn_row.addWidget(self.save_btn)
        left_layout.addLayout(btn_row)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.setObjectName("ClearBtn")
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.clicked.connect(self.on_clear)
        left_layout.addWidget(self.clear_btn)

        left_layout.addStretch()

        # Right Panel: Tabs (Result, History, Trend)
        self.tabs = QTabWidget()
        self.tabs.tabBar().setFont(QFont("Segoe UI", 10, QFont.DemiBold))
        self.tabs.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.tabs.addTab(self._build_result_tab(), "Result")
        self.tabs.addTab(self._build_history_tab(), "History")
        self.tabs.addTab(self._build_trend_tab(), "Trend")

        root_layout.addWidget(left_card, stretch=1)
        root_layout.addWidget(self.tabs, stretch=2)

    def _build_result_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(18)

        header = QLabel("Your BMI Result")
        header.setObjectName("SectionTitle")
        layout.addWidget(header)

        # Big BMI number + badge card
        result_box = QFrame()
        result_box.setStyleSheet(
            "background-color: #0F172A; border: 1px solid #334155; border-radius: 12px;"
        )
        box_layout = QVBoxLayout(result_box)
        box_layout.setContentsMargins(20, 22, 20, 22)
        box_layout.setSpacing(10)
        box_layout.setAlignment(Qt.AlignCenter)

        self.bmi_value_label = QLabel("--.--")
        self.bmi_value_label.setAlignment(Qt.AlignCenter)
        self.bmi_value_label.setFont(QFont("Segoe UI", 42, QFont.Bold))
        self.bmi_value_label.setStyleSheet("color: #F8FAFC; border: none;")

        self.category_badge = QLabel("Enter details and click Calculate")
        self.category_badge.setAlignment(Qt.AlignCenter)
        self.category_badge.setStyleSheet(
            "background-color: #334155; color: #CBD5E1; border-radius: 12px; "
            "padding: 6px 16px; font-weight: 600; font-size: 13px; border: none;"
        )

        box_layout.addWidget(self.bmi_value_label)
        box_layout.addWidget(self.category_badge, alignment=Qt.AlignCenter)
        layout.addWidget(result_box)

        # Colour scale bar
        scale_title = QLabel("BMI Category Scale")
        scale_title.setObjectName("FieldLabel")
        self.scale_bar = BMIScaleBar()
        layout.addWidget(scale_title)
        layout.addWidget(self.scale_bar)

        # Summary info label
        self.summary_label = QLabel(
            "Categories: Underweight (< 18.5) · Normal (18.5–24.9) · "
            "Overweight (25–29.9) · Obese (30+)"
        )
        self.summary_label.setObjectName("MutedLabel")
        self.summary_label.setWordWrap(True)
        layout.addWidget(self.summary_label)

        layout.addStretch()
        return tab

    def _build_history_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        self.history_header = QLabel("History")
        self.history_header.setObjectName("SectionTitle")
        layout.addWidget(self.history_header)

        self.history_table = QTableWidget(0, 6)
        self.history_table.setHorizontalHeaderLabels(
            ["Date & Time", "Weight (kg)", "Height (m)", "BMI", "Category", "Delete"]
        )
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.verticalHeader().setDefaultSectionSize(38)
        self.history_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        header_view = self.history_table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.Stretch)
        for col in range(1, 6):
            header_view.setSectionResizeMode(col, QHeaderView.ResizeToContents)

        layout.addWidget(self.history_table)
        return tab

    def _build_trend_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        self.trend_chart = TrendChart()
        layout.addWidget(self.trend_chart)
        return tab

    def _set_status(self, message: str, is_error: bool = False) -> None:
        color = "#F87171" if is_error else "#4ADE80"
        self.status_label.setStyleSheet(f"color: {color}; font-size: 12px; font-weight: 600;")
        self.status_label.setText(message)

    def _load_users(self, select_user: Optional[str] = None) -> None:
        """Populate the saved users dropdown without crashing on DB errors."""
        try:
            users = self.db.get_users()
        except DatabaseError as exc:
            self._show_db_error(str(exc))
            return

        self.user_combo.blockSignals(True)
        self.user_combo.clear()
        self.user_combo.addItem("-- New / Custom User --", "")
        for user in users:
            self.user_combo.addItem(user, user)

        if select_user:
            idx = self.user_combo.findText(select_user, Qt.MatchFixedString)
            if idx >= 0:
                self.user_combo.setCurrentIndex(idx)
        self.user_combo.blockSignals(False)

        if select_user:
            self._refresh_user_views(select_user)

    def _on_user_selected(self, index: int) -> None:
        user_name = self.user_combo.itemData(index)
        if user_name:
            self.name_input.setText(user_name)
            self._refresh_user_views(user_name)
        else:
            self._refresh_user_views("")

    def _refresh_user_views(self, user_name: str) -> None:
        """Update History table and Trend chart for the selected user."""
        clean_name = user_name.strip()
        if not clean_name:
            self.history_header.setText("History")
            self.history_table.setRowCount(0)
            self.trend_chart.plot_records([], "")
            return

        try:
            desc_records = self.db.get_user_records(clean_name, ascending=False)
            asc_records = list(reversed(desc_records))
        except DatabaseError as exc:
            self._show_db_error(str(exc))
            return

        self.history_header.setText(f"History — {clean_name} ({len(desc_records)} records)")
        self.history_table.clearContents()
        self.history_table.setRowCount(0)
        self.history_table.setRowCount(len(desc_records))

        for row_idx, rec in enumerate(desc_records):
            items = [
                QTableWidgetItem(rec["recorded_at"]),
                QTableWidgetItem(f"{rec['weight']:.2f}"),
                QTableWidgetItem(f"{rec['height']:.2f}"),
                QTableWidgetItem(f"{rec['bmi']:.2f}"),
                QTableWidgetItem(rec["category"]),
            ]
            cat_color = QColor(get_bmi_category(rec["bmi"])["color"])
            items[4].setForeground(cat_color)

            for col_idx, item in enumerate(items):
                if col_idx > 0:
                    item.setTextAlignment(Qt.AlignCenter)
                self.history_table.setItem(row_idx, col_idx, item)

            # Delete icon button in last column
            del_btn = QPushButton()
            del_btn.setObjectName("DeleteRowBtn")
            del_btn.setIcon(self.style().standardIcon(QStyle.SP_TrashIcon))
            del_btn.setToolTip("Delete this record")
            del_btn.setCursor(Qt.PointingHandCursor)
            del_btn.clicked.connect(lambda _checked, r=rec: self._on_delete_record(r))

            btn_cell = QWidget()
            btn_layout = QHBoxLayout(btn_cell)
            btn_layout.setContentsMargins(4, 2, 4, 2)
            btn_layout.setAlignment(Qt.AlignCenter)
            btn_layout.addWidget(del_btn)
            self.history_table.setCellWidget(row_idx, 5, btn_cell)

        self.trend_chart.plot_records(asc_records, clean_name)

    def _on_delete_record(self, rec: Dict) -> None:
        """Ask for confirmation before deleting a record from History."""
        reply = QMessageBox.warning(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete this record for {rec['user_name']}?\n\n"
            f"Date: {rec['recorded_at']}\n"
            f"BMI: {rec['bmi']:.2f} ({rec['category']})",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            self.db.delete_record(rec["id"])
        except DatabaseError as exc:
            self._show_db_error(str(exc))
            return

        self._set_status(f"Deleted record from {rec['recorded_at']}.", is_error=False)
        self._load_users(select_user=rec["user_name"])
        self._refresh_user_views(rec["user_name"])

    def _compute_and_display(self) -> Optional[Dict]:
        """Validate inputs, calculate BMI, and update the Result tab."""
        try:
            name, weight, height = validate_inputs(
                self.name_input.text(),
                self.weight_input.text(),
                self.height_input.text(),
            )
        except ValueError as exc:
            self._set_status(str(exc), is_error=True)
            return None

        bmi = calculate_bmi(weight, height)
        cat = get_bmi_category(bmi)
        min_w, max_w = healthy_weight_range(height)

        self.bmi_value_label.setText(f"{bmi:.2f}")
        self.category_badge.setText(cat["name"])
        self.category_badge.setStyleSheet(
            f"background-color: {cat['bg']}; color: {cat['color']}; "
            f"border: 1px solid {cat['color']}; border-radius: 12px; "
            "padding: 6px 18px; font-weight: 700; font-size: 13px;"
        )
        self.scale_bar.set_bmi(bmi)
        self.summary_label.setText(
            f"Healthy weight range for {height:.2f} m: {min_w} kg – {max_w} kg."
        )
        self._set_status(f"Calculated BMI for {name}: {bmi:.2f} ({cat['name']})", is_error=False)

        self._last_result = {
            "name": name,
            "weight": weight,
            "height": height,
            "bmi": bmi,
            "category": cat["name"],
        }
        return self._last_result

    def on_calculate(self) -> None:
        """Handle Calculate button click."""
        result = self._compute_and_display()
        if result is not None:
            self.tabs.setCurrentIndex(0)

    def on_save_record(self) -> None:
        """Validate, calculate if needed, and save the BMI record to SQLite."""
        result = self._compute_and_display()
        if result is None:
            return

        try:
            self.db.add_record(
                user_name=result["name"],
                weight=result["weight"],
                height=result["height"],
                bmi=result["bmi"],
                category=result["category"],
            )
        except DatabaseError as exc:
            self._show_db_error(str(exc))
            return

        self._set_status(f"Record saved for {result['name']}.", is_error=False)
        self._load_users(select_user=result["name"])

    def on_clear(self) -> None:
        """Reset only the left-side input fields without clearing History or Trend."""
        self.name_input.clear()
        self.weight_input.clear()
        self.height_input.clear()
        self.user_combo.blockSignals(True)
        self.user_combo.setCurrentIndex(0)
        self.user_combo.blockSignals(False)
        self.status_label.setText("")

    def _show_db_error(self, message: str) -> None:
        """Display a friendly database error dialog without crashing."""
        self._set_status("Database error occurred.", is_error=True)
        QMessageBox.warning(self, "Database Error", message)
