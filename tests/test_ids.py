from algorithms.ids import IterativeDeepeningSearch
from core.runner import run_search
from core.trace import StepKind


def test_finds_shallowest_path(romania):
    result = run_search(IterativeDeepeningSearch(), romania)
    assert result.path == ("Arad", "Sibiu", "Fagaras", "Bucharest")
    assert result.cost == 450


def test_depth_limit_rises_one_by_one(romania):
    trace = run_search(IterativeDeepeningSearch(), romania).trace
    limits = [s.info["Derinlik sınırı"] for s in trace if s.kind is StepKind.NEW_ITERATION]
    assert limits == ["0", "1", "2", "3"]


def test_no_entry_deeper_than_limit(romania):
    for step in run_search(IterativeDeepeningSearch(), romania).trace:
        limit = int(step.info.get("Derinlik sınırı", 99))
        for view in step.fringes:
            assert all(e.values["derinlik"] <= limit for e in view.entries)


def test_reports_no_solution(unreachable):
    result = run_search(IterativeDeepeningSearch(), unreachable)
    assert not result.found
    assert result.trace[-1].kind is StepKind.NO_SOLUTION
