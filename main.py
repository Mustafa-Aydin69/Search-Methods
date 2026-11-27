"""Application entry point."""

import sys

from PySide6.QtWidgets import QApplication

from ui import theme
from ui.simulator_window import SimulatorWindow


def main() -> None:
    app = QApplication(sys.argv)
    theme.load_fonts()
    app.setStyleSheet(theme.STYLESHEET)
    window = SimulatorWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
