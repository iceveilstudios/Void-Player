import sys

from PySide6.QtWidgets import QApplication

from .window import MainWindow


def run() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Void Player")
    app.setOrganizationName("Iceveil Studios")
    app.setStyle("Fusion")

    window = MainWindow()
    window.show()

    return app.exec()
