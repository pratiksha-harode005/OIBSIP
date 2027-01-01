"""PyQt5 dark-themed UI for the Random Password Generator."""

import pyperclip
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QFont, QPainter, QPen
from PyQt5.QtWidgets import (
    QCheckBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from generator import MAX_LENGTH, MIN_LENGTH, evaluate_strength, generate_password

STYLESHEET = """
QMainWindow {
    background-color: #0B0F19;
}
QWidget#centralWidget {
    background-color: #0B0F19;
    color: #F1F5F9;
    font-family: "Segoe UI", Arial, sans-serif;
}
QFrame#card {
    background-color: #131A2A;
    border: 1px solid #232D42;
    border-radius: 14px;
}
QLabel#titleLabel {
    color: #F8FAFC;
    font-size: 21px;
    font-weight: 700;
}
QLabel#subtitleLabel {
    color: #94A3B8;
    font-size: 12px;
}
QLabel#sectionTitle {
    color: #CBD5E1;
    font-size: 13px;
    font-weight: 600;
}
QLabel#hintLabel {
    color: #64748B;
    font-size: 11px;
}
QLabel#errorLabel {
    color: #FCA5A5;
    background-color: #450A0A;
    border: 1px solid #DC2626;
    border-radius: 10px;
    padding: 8px 12px;
    font-size: 12px;
}
QLabel#copiedLabel {
    color: #4ADE80;
    font-size: 12px;
    font-weight: 700;
}
QLineEdit#passwordDisplay {
    background-color: #080C14;
    color: #38BDF8;
    border: 1px solid #232D42;
    border-radius: 10px;
    padding: 12px 16px;
    selection-background-color: #0284C7;
}
QPushButton {
    outline: none;
}
QPushButton#primaryButton {
    background-color: #2563EB;
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 11px 18px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton#primaryButton:hover {
    background-color: #3B82F6;
}
QPushButton#primaryButton:pressed {
    background-color: #1D4ED8;
}
QPushButton#secondaryButton {
    background-color: #1E293B;
    color: #E2E8F0;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 11px 16px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton#secondaryButton:hover {
    background-color: #283548;
    border-color: #475569;
}
QPushButton#secondaryButton:pressed {
    background-color: #162032;
}
QCheckBox {
    color: #E2E8F0;
    font-size: 13px;
    spacing: 10px;
    outline: none;
}
QSpinBox {
    background-color: #0B0F19;
    color: #F8FAFC;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 13px;
    font-weight: 600;
    min-width: 58px;
}
QSpinBox::up-button, QSpinBox::down-button {
    background-color: #1E293B;
    border: none;
    width: 18px;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background-color: #334155;
}
QSlider::groove:horizontal {
    height: 6px;
    background-color: #1E293B;
    border-radius: 3px;
}
QSlider::sub-page:horizontal {
    background-color: #3B82F6;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background-color: #38BDF8;
    border: 2px solid #0B0F19;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 9px;
}
QSlider::handle:horizontal:hover {
    background-color: #7DD3FC;
}
QProgressBar {
    background-color: #080C14;
    border: 1px solid #232D42;
    border-radius: 5px;
    height: 9px;
}
QListWidget {
    background-color: #080C14;
    color: #CBD5E1;
    border: 1px solid #232D42;
    border-radius: 10px;
    padding: 6px;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 12px;
    outline: none;
}
QListWidget::item {
    padding: 7px 10px;
    border-radius: 6px;
    margin: 2px 0;
}
QListWidget::item:hover {
    background-color: #162032;
    color: #F8FAFC;
}
QListWidget::item:selected {
    background-color: #1E293B;
    color: #38BDF8;
}
QScrollBar:vertical {
    background: #080C14;
    width: 8px;
    margin: 4px 2px 4px 0;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #334155;
    min-height: 24px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #475569;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
    height: 0px;
}
QScrollBar:horizontal {
    background: #080C14;
    height: 8px;
    margin: 0 4px 2px 4px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: #334155;
    min-width: 24px;
    border-radius: 4px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: none;
    width: 0px;
}
"""

STRENGTH_COLORS = {
    "Weak": "#EF4444",
    "Medium": "#F59E0B",
    "Strong": "#22C55E",
}


class StyledCheckBox(QCheckBox):
    """QCheckBox with a crisp custom-drawn dark indicator and white checkmark."""

    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.NoFocus)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        box_size = 18
        y_offset = (self.height() - box_size) // 2

        if self.isChecked():
            painter.setBrush(QColor("#2563EB"))
            painter.setPen(QPen(QColor("#3B82F6"), 1.5))
        else:
            painter.setBrush(QColor("#0B0F19"))
            painter.setPen(QPen(QColor("#475569"), 1.5))

        painter.drawRoundedRect(0, y_offset, box_size, box_size, 5, 5)

        if self.isChecked():
            pen = QPen(QColor("#FFFFFF"), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            painter.setPen(pen)
            painter.drawLine(4, y_offset + 9, 8, y_offset + 13)
            painter.drawLine(8, y_offset + 13, 14, y_offset + 5)

        painter.setPen(QColor("#E2E8F0"))
        painter.setFont(self.font())
        text_rect = self.rect().adjusted(box_size + 10, 0, 0, 0)
        painter.drawText(text_rect, Qt.AlignVCenter | Qt.AlignLeft, self.text())


class PasswordGeneratorWindow(QMainWindow):
    """Main application window for generating and managing session passwords."""

    def __init__(self) -> None:
        super().__init__()
        self.session_history: list[str] = []
        self._copied_timer = QTimer(self)
        self._copied_timer.setSingleShot(True)
        self._copied_timer.timeout.connect(self._clear_copied_message)

        self.setWindowTitle("Random Password Generator")
        self.setMinimumSize(520, 700)
        self.resize(580, 740)
        self.setStyleSheet(STYLESHEET)

        self._build_ui()
        self._connect_signals()
        self.on_generate(auto_copy=False)

    def _create_card(self) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setObjectName("card")
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)
        return card, layout

    def _build_ui(self) -> None:
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(22, 20, 22, 20)
        root.setSpacing(14)

        # Header
        header_layout = QVBoxLayout()
        header_layout.setSpacing(3)
        title = QLabel("Random Password Generator")
        title.setObjectName("titleLabel")
        subtitle = QLabel("Cryptographically secure passwords using Python's secrets module")
        subtitle.setObjectName("subtitleLabel")
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        root.addLayout(header_layout)

        # Card 1: Password Display + Strength + Actions
        display_card, display_layout = self._create_card()
        self.password_display = QLineEdit()
        self.password_display.setObjectName("passwordDisplay")
        self.password_display.setReadOnly(True)
        self.password_display.setAlignment(Qt.AlignCenter)
        self.password_display.setFont(QFont("Consolas", 16, QFont.Bold))
        self.password_display.setMinimumHeight(54)
        display_layout.addWidget(self.password_display)

        # Strength row
        strength_row = QHBoxLayout()
        strength_caption = QLabel("Strength:")
        strength_caption.setObjectName("sectionTitle")
        self.strength_label = QLabel("Strong")
        self.strength_label.setObjectName("sectionTitle")
        self.copied_label = QLabel("")
        self.copied_label.setObjectName("copiedLabel")
        self.copied_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        strength_row.addWidget(strength_caption)
        strength_row.addWidget(self.strength_label)
        strength_row.addStretch()
        strength_row.addWidget(self.copied_label)
        display_layout.addLayout(strength_row)

        self.strength_bar = QProgressBar()
        self.strength_bar.setRange(0, 100)
        self.strength_bar.setTextVisible(False)
        display_layout.addWidget(self.strength_bar)

        # Action buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        self.generate_btn = QPushButton("Generate Password")
        self.generate_btn.setObjectName("primaryButton")
        self.generate_btn.setCursor(Qt.PointingHandCursor)
        self.generate_btn.setFocusPolicy(Qt.NoFocus)

        self.copy_btn = QPushButton("Copy to Clipboard")
        self.copy_btn.setObjectName("secondaryButton")
        self.copy_btn.setCursor(Qt.PointingHandCursor)
        self.copy_btn.setFocusPolicy(Qt.NoFocus)

        btn_row.addWidget(self.generate_btn, 2)
        btn_row.addWidget(self.copy_btn, 1)
        display_layout.addLayout(btn_row)
        root.addWidget(display_card)

        # Inline error banner (hidden unless validation fails)
        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        root.addWidget(self.error_label)

        # Card 2: Options (Length + Character Types + Ambiguous)
        options_card, options_layout = self._create_card()
        length_header = QHBoxLayout()
        length_title = QLabel("Password Length")
        length_title.setObjectName("sectionTitle")
        self.length_spinbox = QSpinBox()
        self.length_spinbox.setRange(MIN_LENGTH, MAX_LENGTH)
        self.length_spinbox.setValue(16)
        self.length_spinbox.setAlignment(Qt.AlignCenter)
        length_header.addWidget(length_title)
        length_header.addStretch()
        length_header.addWidget(self.length_spinbox)
        options_layout.addLayout(length_header)

        self.length_slider = QSlider(Qt.Horizontal)
        self.length_slider.setRange(MIN_LENGTH, MAX_LENGTH)
        self.length_slider.setValue(16)
        self.length_slider.setCursor(Qt.PointingHandCursor)
        options_layout.addWidget(self.length_slider)

        types_title = QLabel("Character Types (select at least 2)")
        types_title.setObjectName("sectionTitle")
        options_layout.addWidget(types_title)

        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(10)
        self.upper_cb = StyledCheckBox("Uppercase (A-Z)")
        self.lower_cb = StyledCheckBox("Lowercase (a-z)")
        self.digits_cb = StyledCheckBox("Numbers (0-9)")
        self.symbols_cb = StyledCheckBox("Symbols (!@#$...)")
        for cb in (self.upper_cb, self.lower_cb, self.digits_cb, self.symbols_cb):
            cb.setChecked(True)
            cb.setMinimumHeight(24)

        grid.addWidget(self.upper_cb, 0, 0)
        grid.addWidget(self.lower_cb, 0, 1)
        grid.addWidget(self.digits_cb, 1, 0)
        grid.addWidget(self.symbols_cb, 1, 1)
        options_layout.addLayout(grid)

        self.ambiguous_cb = StyledCheckBox("Exclude ambiguous characters (0, O, l, 1, I)")
        self.ambiguous_cb.setMinimumHeight(24)
        options_layout.addWidget(self.ambiguous_cb)
        root.addWidget(options_card)

        # Card 3: Session History (Last 5 passwords, memory-only)
        history_card, history_layout = self._create_card()
        history_header = QHBoxLayout()
        history_title = QLabel("Recent Passwords (Session Only — Last 5)")
        history_title.setObjectName("sectionTitle")
        history_hint = QLabel("Double-click to copy")
        history_hint.setObjectName("hintLabel")
        history_header.addWidget(history_title)
        history_header.addStretch()
        history_header.addWidget(history_hint)
        history_layout.addLayout(history_header)

        self.history_list = QListWidget()
        self.history_list.setMinimumHeight(168)
        self.history_list.setFocusPolicy(Qt.NoFocus)
        self.history_list.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        history_layout.addWidget(self.history_list)
        root.addWidget(history_card, 1)

    def _connect_signals(self) -> None:
        self.length_slider.valueChanged.connect(self.length_spinbox.setValue)
        self.length_spinbox.valueChanged.connect(self.length_slider.setValue)
        self.generate_btn.clicked.connect(lambda: self.on_generate(auto_copy=True))
        self.copy_btn.clicked.connect(self.on_copy)
        self.history_list.itemDoubleClicked.connect(self._on_history_item_clicked)

    def _selected_types_count(self) -> int:
        return sum(
            cb.isChecked()
            for cb in (self.upper_cb, self.lower_cb, self.digits_cb, self.symbols_cb)
        )

    def _update_strength_indicator(self, password: str) -> None:
        label, score = evaluate_strength(password, self._selected_types_count())
        color = STRENGTH_COLORS[label]
        self.strength_label.setText(label)
        self.strength_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 13px;")
        self.strength_bar.setValue(score)
        self.strength_bar.setStyleSheet(
            f"QProgressBar::chunk {{ background-color: {color}; border-radius: 4px; }}"
        )

    def _show_copied_message(self, text: str = "Copied!") -> None:
        self.copied_label.setText(text)
        self._copied_timer.start(2000)

    def _clear_copied_message(self) -> None:
        self.copied_label.setText("")

    def _copy_to_clipboard(self, text: str) -> bool:
        try:
            pyperclip.copy(text)
            return True
        except pyperclip.PyperclipException:
            return False

    def _add_to_history(self, password: str) -> None:
        self.session_history.insert(0, password)
        self.session_history = self.session_history[:5]
        self.history_list.clear()
        self.history_list.addItems(self.session_history)

    def on_generate(self, auto_copy: bool = True) -> None:
        """Validate options, generate a password, update UI, and copy if requested."""
        try:
            password = generate_password(
                length=self.length_spinbox.value(),
                use_upper=self.upper_cb.isChecked(),
                use_lower=self.lower_cb.isChecked(),
                use_digits=self.digits_cb.isChecked(),
                use_symbols=self.symbols_cb.isChecked(),
                exclude_ambiguous=self.ambiguous_cb.isChecked(),
            )
        except ValueError as exc:
            self.error_label.setText(str(exc))
            self.error_label.show()
            return

        self.error_label.hide()
        self.password_display.setText(password)
        self._update_strength_indicator(password)
        self._add_to_history(password)

        if auto_copy and self._copy_to_clipboard(password):
            self._show_copied_message("Copied!")

    def on_copy(self) -> None:
        """Copy the currently displayed password to the clipboard."""
        password = self.password_display.text()
        if not password:
            return
        if self._copy_to_clipboard(password):
            self._show_copied_message("Copied!")
        else:
            self.error_label.setText("Could not access the system clipboard.")
            self.error_label.show()

    def _on_history_item_clicked(self, item) -> None:
        if self._copy_to_clipboard(item.text()):
            self._show_copied_message("Copied from history!")
