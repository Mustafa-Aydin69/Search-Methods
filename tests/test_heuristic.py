from pathlib import Path

import pytest

from core.heuristic import TableHeuristic
from core.map_loader import load_map

ROMANIA = Path(__file__).parent.parent / "data" / "romania.json"


@pytest.fixture
def romania():
    data = load_map(ROMANIA)
    h = TableHeuristic("Kuş uçuşu mesafe", data.straight_line_distance)
    return data.problem, h


def test_goal_estimate_is_zero(romania):
    problem, h = romania
    assert h(problem.goal) == 0


def test_unknown_node_raises():
    h = TableHeuristic("test", {"A": 1})
    with pytest.raises(KeyError):
        h("B")


def test_straight_line_distance_is_consistent(romania):
    # Consistency (h(a) <= cost(a, b) + h(b)) guarantees A* finds the cheapest path.
    problem, h = romania
    for a, b, cost in problem.graph.edges():
        assert h(a) <= cost + h(b)
        assert h(b) <= cost + h(a)
