"""Dev helper: renders the welcome screen offscreen. Usage: python -m tests.screenshot_welcome out.png [step]"""

import sys

from PySide6.QtWidgets import QApplication

from algorithms.astar import AStarSearch
from core.heuristic import TableHeuristic
from core.map_loader import load_map
from core.paths import ROMANIA_MAP
from ui import theme
from ui.welcome_window import WelcomeWindow


def main() -> None:
    app = QApplication(sys.argv)
    theme.load_fonts()
    app.setStyleSheet(theme.STYLESHEET)
    data = load_map(ROMANIA_MAP)
    window = WelcomeWindow(data, AStarSearch(TableHeuristic("h", data.straight_line_distance)))
    window.show()
    if len(sys.argv) > 2:
        window._show(int(sys.argv[2]))
    app.processEvents()
    window.grab().save(sys.argv[1])


if __name__ == "__main__":
    main()
