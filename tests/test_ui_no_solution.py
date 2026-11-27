"""The 'Çözüm yok' message must reach the screen, not only the result object."""

import pytest

from algorithms.registry import create_algorithms
from core.graph import Graph
from core.heuristic import TableHeuristic
from core.map_loader import MapData
from core.problem import SearchProblem


@pytest.fixture
def window(qt_app):
    from ui.simulator_window import SimulatorWindow

    # Two islands: A-B-C and D-E. The goal E cannot be reached from A.
    g = Graph()
    for i, n in enumerate("ABCDE"):
        g.add_node(n, (i * 100.0, 0.0))
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    g.add_edge("D", "E", 1)
    distances = {n: 0.0 for n in "ABCDE"}
    data = MapData("Bağlantısız test haritası", SearchProblem(g, "A", "E"), distances)
    return SimulatorWindow(data, create_algorithms(TableHeuristic("Sıfır", distances)))


@pytest.mark.parametrize("index", range(6))
def test_result_panel_says_no_solution(window, index):
    window.algorithm_combo.setCurrentIndex(index)
    window.player.last()
    assert "Çözüm yok" in window.result_panel.status.text()
    assert window.result_panel.path.text() == "Yol yok"


def test_comparison_table_says_no_solution(window):
    window.run_all()
    table = window.comparison_table
    assert table.rowCount() == 5
    assert all(table.item(row, 1).text() == "Çözüm yok" for row in range(5))
