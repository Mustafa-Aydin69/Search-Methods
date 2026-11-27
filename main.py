"""Application entry point: welcome screen first, simulator on demand."""

import sys

from PySide6.QtWidgets import QApplication

from algorithms.astar import AStarSearch
from algorithms.registry import create_algorithms
from core.heuristic import TableHeuristic
from core.map_loader import load_map
from core.paths import ROMANIA_MAP
from ui import theme
from ui.how_it_works_dialog import HowItWorksDialog
from ui.simulator_window import SimulatorWindow
from ui.welcome_window import WelcomeWindow


def main() -> None:
    app = QApplication(sys.argv)
    theme.load_fonts()
    app.setStyleSheet(theme.STYLESHEET)

    map_data = load_map(ROMANIA_MAP)
    heuristic = TableHeuristic("Kuş uçuşu mesafe", map_data.straight_line_distance)
    welcome = WelcomeWindow(map_data, AStarSearch(heuristic))
    algorithms = create_algorithms(heuristic)
    windows = {}

    def open_simulator() -> None:
        if "simulator" not in windows:
            windows["simulator"] = SimulatorWindow(map_data, algorithms)
        windows["simulator"].show()
        welcome.close()

    def show_how_it_works() -> None:
        problem = map_data.problem
        HowItWorksDialog(algorithms, problem.start, problem.goal, welcome).exec()

    welcome.open_simulator.connect(open_simulator)
    welcome.show_how_it_works.connect(show_how_it_works)
    welcome.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
