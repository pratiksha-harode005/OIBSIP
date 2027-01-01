"""Entry point for the PyQt5 Random Password Generator application."""

import sys

from PyQt5.QtWidgets import QApplication

from ui import PasswordGeneratorWindow


def main() -> int:
    """Initialize the Qt application and show the main window."""
    app = QApplication(sys.argv)
    window = PasswordGeneratorWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
