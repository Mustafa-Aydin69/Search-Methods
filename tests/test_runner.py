import pytest

from core.graph import Graph
from core.problem import SearchProblem
from core.runner import run_search
from core.search import SearchAlgorithm, SearchOutcome, path_cost
from core.trace import SearchStep, StepKind


class FixedPathAlgorithm(SearchAlgorithm):
    """Test double: always reports the direct edge and counts its runs."""

    name = "Fixed"
    description = "test"

    def __init__(self):
        self.runs = 0

    def search(self, problem, recorder):
        self.runs += 1
        recorder.record(lambda: SearchStep(StepKind.START, "start", selected=problem.start))
        recorder.record(lambda: SearchStep(StepKind.GOAL, "goal", selected=problem.goal))
        path = (problem.start, problem.goal)
        return SearchOutcome(path, path_cost(problem.graph, path))


@pytest.fixture
def problem():
    g = Graph()
    g.add_node("A")
    g.add_node("B")
    g.add_edge("A", "B", 7)
    return SearchProblem(g, "A", "B")


def test_result_has_path_cost_time_and_trace(problem):
    result = run_search(FixedPathAlgorithm(), problem)
    assert result.found
    assert result.path == ("A", "B")
    assert result.cost == 7
    assert result.elapsed_seconds >= 0
    assert [s.kind for s in result.trace] == [StepKind.START, StepKind.GOAL]


def test_warm_up_plus_timed_runs_plus_one_recording_run(problem):
    algo = FixedPathAlgorithm()
    result = run_search(algo, problem, timing_repeats=5)
    assert result.timing_runs == 5
    assert algo.runs == 1 + 5 + 1


def test_min_duration_repeats_fast_searches(problem):
    result = run_search(FixedPathAlgorithm(), problem, min_duration=0.02)
    assert result.timing_runs > 1
    assert result.elapsed_seconds < 0.02  # reported time is the per-run average


def test_no_solution_outcome():
    outcome = SearchOutcome.no_solution()
    assert outcome.path is None and outcome.cost is None
