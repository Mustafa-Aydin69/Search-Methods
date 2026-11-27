from pathlib import Path

import pytest

from core.graph import Graph
from core.map_loader import load_map
from core.problem import SearchProblem

ROMANIA = Path(__file__).parent.parent / "data" / "romania.json"


def test_edges_are_undirected():
    g = Graph()
    g.add_node("A")
    g.add_node("B")
    g.add_edge("A", "B", 5)
    assert g.cost("A", "B") == g.cost("B", "A") == 5


def test_neighbors_are_alphabetical():
    g = Graph()
    for n in "CAB":
        g.add_node(n)
    g.add_edge("A", "C", 1)
    g.add_edge("A", "B", 2)
    assert [n.name for n in g.neighbors("A")] == ["B", "C"]


def test_negative_cost_rejected():
    g = Graph()
    g.add_node("A")
    g.add_node("B")
    with pytest.raises(ValueError):
        g.add_edge("A", "B", -1)


def test_problem_rejects_unknown_goal():
    g = Graph()
    g.add_node("A")
    with pytest.raises(ValueError):
        SearchProblem(g, "A", "Z")


def test_romania_map_loads():
    data = load_map(ROMANIA)
    assert len(data.problem.graph.nodes) == 20
    assert len(data.problem.graph.edges()) == 23
    assert data.problem.start == "Arad"
    assert data.problem.goal == "Bucharest"
    assert data.problem.graph.cost("Pitesti", "Bucharest") == 101
