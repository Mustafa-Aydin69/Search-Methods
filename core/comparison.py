"""Runs several algorithms on the same problem for the side-by-side comparison."""

from __future__ import annotations

from collections.abc import Iterable

from core.problem import SearchProblem
from core.runner import run_search
from core.search import SearchAlgorithm, SearchResult

# The assignment leaves BDS out of the comparison table.
EXCLUDED_FROM_COMPARISON = frozenset({"BDS"})


def run_comparison(
    algorithms: Iterable[SearchAlgorithm],
    problem: SearchProblem,
    excluded: frozenset[str] = EXCLUDED_FROM_COMPARISON,
    **run_options,
) -> list[SearchResult]:
    return [run_search(a, problem, **run_options) for a in algorithms if a.name not in excluded]
