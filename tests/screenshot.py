"""Dev helper: renders the simulator offscreen to a PNG for visual checks.

Usage: QT_QPA_PLATFORM=offscreen python -m tests.screenshot out.png
"""

import sys

from PySide6.QtWidgets import QApplication

from core.paths import ROMANIA_MAP
from core.map_loader import load_map
from ui import theme
from ui.simulator_window import SimulatorWindow


def main() -> None:
    app = QApplication(sys.argv)
    theme.load_fonts()
    app.setStyleSheet(theme.STYLESHEET)
    window = SimulatorWindow(load_map(ROMANIA_MAP))
    window.show()
    if len(sys.argv) > 2:
        # Optional: show step N of an algorithm run (ucs, bds, rbfs) for visual checks.
        from algorithms.bds import BidirectionalSearch
        from algorithms.rbfs import RecursiveBestFirstSearch
        from algorithms.ucs import UniformCostSearch
        from core.heuristic import TableHeuristic
        from core.runner import run_search
        h = TableHeuristic("sld", window.map_data.straight_line_distance)
        algo = {"ucs": UniformCostSearch(), "bds": BidirectionalSearch(),
                "rbfs": RecursiveBestFirstSearch(h)}[sys.argv[3] if len(sys.argv) > 3 else "ucs"]
        trace = run_search(algo, window.map_data.problem).trace
        window.load_trace(trace)
        window.player.go_to(int(sys.argv[2]) % len(trace))
    app.processEvents()
    window.grab().save(sys.argv[1] if len(sys.argv) > 1 else "screenshot.png")


if __name__ == "__main__":
    main()
