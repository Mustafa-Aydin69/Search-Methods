"""Application entry point: welcome screen first, simulator on demand."""

import sys

from PySide6.QtWidgets import QApplication

from algorithms.astar import AStarSearch
from algorithms.registry import create_algorithms
from core.heuristic import TableHeuristic
from core.map_loader import load_map
from core.paths import ROMANIA_MAP
from ui import theme
from ui.simulator_window import SimulatorWindow
from ui.welcome_window import WelcomeWindow


def main() -> None:
    app = QApplication(sys.argv)
    theme.load_fonts()
    app.setStyleSheet(theme.STYLESHEET)

    map_data = load_map(ROMANIA_MAP)
    heuristic = TableHeuristic("Kuş uçuşu mesafe", map_data.straight_line_distance)
    welcome = WelcomeWindow(map_data, AStarSearch(heuristic))
    windows = {}

    def open_simulator() -> None:
        if "simulator" not in windows:
            windows["simulator"] = SimulatorWindow(map_data, create_algorithms(heuristic))
        windows["simulator"].show()
        welcome.close()

    welcome.open_simulator.connect(open_simulator)
    welcome.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
