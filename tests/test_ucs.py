from algorithms.ucs import UniformCostSearch
from core.runner import run_search
from core.trace import StepKind
from tests.conftest import OPTIMAL_COST, OPTIMAL_PATH


def test_finds_cheapest_path(romania):
    result = run_search(UniformCostSearch(), romania)
    assert result.path == OPTIMAL_PATH
    assert result.cost == OPTIMAL_COST


def test_trace_starts_and_ends_correctly(romania):
    trace = run_search(UniformCostSearch(), romania).trace
    assert trace[0].kind is StepKind.START
    assert trace[-1].kind is StepKind.GOAL


def test_fringe_is_sorted_by_g(romania):
    for step in run_search(UniformCostSearch(), romania).trace:
        for view in step.fringes:
            gs = [e.values["g"] for e in view.entries]
            assert gs == sorted(gs)


def test_reports_no_solution(unreachable):
    result = run_search(UniformCostSearch(), unreachable)
    assert not result.found
    assert result.trace[-1].kind is StepKind.NO_SOLUTION
