"""Dev helper: renders the simulator offscreen to a PNG for visual checks.

Usage: QT_QPA_PLATFORM=offscreen python -m tests.screenshot out.png [step] [algorithm]
"""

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
    if len(sys.argv) > 2:
        # Optional: step N, then optional algorithm name (UCS, IDS, BDS, A*, SMA*, RBFS).
        if len(sys.argv) > 3:
            window.algorithm_combo.setCurrentText(sys.argv[3])
        window.player.go_to(int(sys.argv[2]) % window.player.length)
    if "--run-all" in sys.argv:
        window.run_all()
        app.processEvents()
        window.comparison_dialog.grab().save(sys.argv[1].replace(".png", "_comparison.png"))
    app.processEvents()
    window.grab().save(sys.argv[1] if len(sys.argv) > 1 else "screenshot.png")


if __name__ == "__main__":
    main()
