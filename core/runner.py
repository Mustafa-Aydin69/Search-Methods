"""Runs an algorithm twice: once timed without recording, once recording the trace."""

from __future__ import annotations

import time

from core.problem import SearchProblem
from core.search import SearchAlgorithm, SearchResult
from core.trace import NullRecorder, TraceRecorder


def run_search(
    algorithm: SearchAlgorithm,
    problem: SearchProblem,
    timing_repeats: int = 1,
) -> SearchResult:
    if timing_repeats < 1:
        raise ValueError("timing_repeats must be at least 1")

    # Timed separately from recording: snapshotting the fringe every step costs
    # far more than the search itself and would hide real speed differences.
    null = NullRecorder()
    started = time.perf_counter()
    for _ in range(timing_repeats):
        outcome = algorithm.search(problem, null)
    elapsed = (time.perf_counter() - started) / timing_repeats

    recorder = TraceRecorder()
    algorithm.search(problem, recorder)

    return SearchResult(
        algorithm=algorithm.name,
        path=outcome.path,
        cost=outcome.cost,
        elapsed_seconds=elapsed,
        trace=recorder.trace,
    )
