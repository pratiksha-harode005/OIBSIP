"""Entry point for the PyQt5 Desktop Weather App."""

import sys

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

from ui import WeatherWindow


def main() -> int:
    """Initialize the Qt application and launch the main weather window."""
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    window = WeatherWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
