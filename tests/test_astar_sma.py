import pytest

from algorithms.astar import AStarSearch
from algorithms.sma_star import SMAStarSearch
from core.runner import run_search
from core.trace import StepKind
from tests.conftest import OPTIMAL_COST, OPTIMAL_PATH


def test_astar_finds_cheapest_path(romania, sld):
    result = run_search(AStarSearch(sld), romania)
    assert result.path == OPTIMAL_PATH
    assert result.cost == OPTIMAL_COST


def test_astar_fringe_sorted_by_f(romania, sld):
    for step in run_search(AStarSearch(sld), romania).trace:
        for view in step.fringes:
            fs = [e.values["f"] for e in view.entries]
            assert fs == sorted(fs)
            assert all(e.values["f"] == e.values["g"] + e.values["h"] for e in view.entries)


def test_astar_expands_fewer_nodes_than_ucs(romania, sld):
    from algorithms.ucs import UniformCostSearch

    def selections(algo):
        return sum(s.kind is StepKind.SELECT for s in run_search(algo, romania).trace)

    assert selections(AStarSearch(sld)) < selections(UniformCostSearch())


@pytest.mark.parametrize("memory", [5, 6, 8, 10, 20])
def test_sma_finds_cheapest_path_with_enough_memory(romania, sld, memory):
    result = run_search(SMAStarSearch(sld, memory_limit=memory), romania)
    assert result.path == OPTIMAL_PATH
    assert result.cost == OPTIMAL_COST


def test_sma_never_exceeds_memory(romania, sld):
    for step in run_search(SMAStarSearch(sld, memory_limit=5), romania).trace:
        used, limit = map(int, step.info["Bellek"].split(" / "))
        assert used <= limit


def test_sma_forgets_when_memory_is_tight(romania, sld):
    trace = run_search(SMAStarSearch(sld, memory_limit=5), romania).trace
    assert any(s.kind is StepKind.FORGET for s in trace)


def test_sma_returns_best_path_that_fits_in_memory(romania, sld):
    # The 418 path needs 5 nodes; with 4 slots the best reachable one is the 4-node 450 path.
    result = run_search(SMAStarSearch(sld, memory_limit=4), romania)
    assert result.path == ("Arad", "Sibiu", "Fagaras", "Bucharest")
    assert result.cost == 450


def test_sma_fails_when_no_path_fits(romania, sld):
    # Every Arad-Bucharest path has at least 4 nodes.
    result = run_search(SMAStarSearch(sld, memory_limit=3), romania)
    assert not result.found


def test_sma_reports_no_solution(unreachable, zero_h):
    result = run_search(SMAStarSearch(zero_h), unreachable)
    assert not result.found
    assert result.trace[-1].kind is StepKind.NO_SOLUTION


def test_astar_reports_no_solution(unreachable, zero_h):
    assert not run_search(AStarSearch(zero_h), unreachable).found
