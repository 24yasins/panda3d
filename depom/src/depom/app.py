from __future__ import annotations
import sys

from .database import init_db


def main() -> int:
    # Import Qt at runtime to avoid import errors in environments without GUI libs
    from PySide6.QtWidgets import QApplication
    from .ui.main_window import MainWindow

    init_db()
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())