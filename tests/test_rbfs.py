from algorithms.rbfs import RecursiveBestFirstSearch
from core.runner import run_search
from core.trace import StepKind
from tests.conftest import OPTIMAL_COST, OPTIMAL_PATH


def test_finds_cheapest_path(romania, sld):
    result = run_search(RecursiveBestFirstSearch(sld), romania)
    assert result.path == OPTIMAL_PATH
    assert result.cost == OPTIMAL_COST


def test_backtracks_from_fagaras_branch(romania, sld):
    # Classic RBFS behaviour on this map: it tries Rimnicu, switches to Fagaras, then returns.
    trace = run_search(RecursiveBestFirstSearch(sld), romania).trace
    backtracked = [s.selected for s in trace if s.kind is StepKind.BACKTRACK]
    assert "Rimnicu Vilcea" in backtracked
    assert "Fagaras" in backtracked


def test_shows_stack_and_alternatives(romania, sld):
    for step in run_search(RecursiveBestFirstSearch(sld), romania).trace:
        if step.kind is StepKind.SELECT:
            titles = [v.title for v in step.fringes]
            assert titles == ["Arama yığını (üstten alta)", "Bekleyen alternatifler"]
            assert step.fringes[0].entries[0].node == step.selected


def test_reports_no_solution(unreachable, zero_h):
    result = run_search(RecursiveBestFirstSearch(zero_h), unreachable)
    assert not result.found
    assert result.trace[-1].kind is StepKind.NO_SOLUTION
