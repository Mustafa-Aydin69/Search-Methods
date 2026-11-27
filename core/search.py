"""Contract shared by all search algorithms and the result shown to the user."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from core.graph import Graph
from core.problem import SearchProblem
from core.trace import StepRecorder, Trace


@dataclass(frozen=True)
class SearchOutcome:
    """What an algorithm returns: the path found, or None when there is no solution."""

    path: tuple[str, ...] | None
    cost: float | None

    @classmethod
    def no_solution(cls) -> SearchOutcome:
        return cls(None, None)


@dataclass(frozen=True)
class SearchResult:
    algorithm: str
    path: tuple[str, ...] | None
    cost: float | None
    elapsed_seconds: float  # average of `timing_runs` runs without recording
    trace: Trace
    timing_runs: int = 1

    @property
    def found(self) -> bool:
        return self.path is not None


class SearchAlgorithm(ABC):
    name: str
    description: str

    @abstractmethod
    def search(self, problem: SearchProblem, recorder: StepRecorder) -> SearchOutcome: ...


def path_cost(graph: Graph, path: tuple[str, ...]) -> float:
    return sum(graph.cost(a, b) for a, b in zip(path, path[1:]))
