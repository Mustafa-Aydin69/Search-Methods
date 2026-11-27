from algorithms.bds import BidirectionalSearch
from core.runner import run_search
from core.trace import StepKind
from tests.conftest import OPTIMAL_COST, OPTIMAL_PATH


def test_finds_cheapest_path(romania):
    result = run_search(BidirectionalSearch(), romania)
    assert result.path == OPTIMAL_PATH
    assert result.cost == OPTIMAL_COST


def test_every_step_shows_two_fringes(romania):
    for step in run_search(BidirectionalSearch(), romania).trace:
        if step.kind in (StepKind.SELECT, StepKind.EXPAND):
            assert len(step.fringes) == 2


def test_reports_no_solution(unreachable):
    result = run_search(BidirectionalSearch(), unreachable)
    assert not result.found
    assert result.trace[-1].kind is StepKind.NO_SOLUTION
