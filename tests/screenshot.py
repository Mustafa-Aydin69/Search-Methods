"""Dev helper: renders the simulator offscreen to a PNG for visual checks.

Usage: QT_QPA_PLATFORM=offscreen python -m tests.screenshot out.png
"""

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
    app.processEvents()
    window.grab().save(sys.argv[1] if len(sys.argv) > 1 else "screenshot.png")


if __name__ == "__main__":
    main()
