from pathlib import Path

import pytest

from core.graph import Graph
from core.heuristic import TableHeuristic
from core.map_loader import load_map
from core.problem import SearchProblem

ROMANIA = Path(__file__).parent.parent / "data" / "romania.json"

OPTIMAL_PATH = ("Arad", "Sibiu", "Rimnicu Vilcea", "Pitesti", "Bucharest")
OPTIMAL_COST = 418


@pytest.fixture
def romania():
    return load_map(ROMANIA).problem


@pytest.fixture
def sld():
    return TableHeuristic("Kuş uçuşu mesafe", load_map(ROMANIA).straight_line_distance)


@pytest.fixture
def unreachable():
    """Goal 'D' sits on an island with no road to the start."""
    g = Graph()
    for n in "ABCD":
        g.add_node(n)
    g.add_edge("A", "B", 1)
    g.add_edge("B", "C", 1)
    return SearchProblem(g, "A", "D")


@pytest.fixture
def zero_h():
    return TableHeuristic("Sıfır", {n: 0 for n in "ABCD"})
