#!/usr/bin/env python3

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from ui.main_window import GroundControlStation


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    qss_path = Path(__file__).resolve().parent / "ui" / "style.qss"
    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding="utf-8"))

    window = GroundControlStation()
    window.showMaximized()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
