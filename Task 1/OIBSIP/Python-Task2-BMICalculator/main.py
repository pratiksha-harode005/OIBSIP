"""Application entry point for the PyQt5 BMI Calculator."""

import sys

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QMessageBox

from database import BMIDatabase, DatabaseError
from ui import BMICalculatorWindow


def main() -> int:
    """Initialize the Qt application, database, and main window."""
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName("BMI Calculator")

    try:
        db = BMIDatabase()
    except DatabaseError as exc:
        QMessageBox.critical(
            None,
            "Database Initialization Error",
            f"Unable to open the BMI database.\n\n{exc}",
        )
        return 1

    window = BMICalculatorWindow(db)
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
