"""Application entry point."""

import sys

from PySide6.QtWidgets import QApplication

from core.paths import ROMANIA_MAP
from algorithms.registry import create_algorithms
from core.heuristic import TableHeuristic
from core.map_loader import load_map
from ui import theme
from ui.simulator_window import SimulatorWindow


def main() -> None:
    app = QApplication(sys.argv)
    theme.load_fonts()
    app.setStyleSheet(theme.STYLESHEET)
    map_data = load_map(ROMANIA_MAP)
    heuristic = TableHeuristic("Kuş uçuşu mesafe", map_data.straight_line_distance)
    window = SimulatorWindow(map_data, create_algorithms(heuristic))
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
