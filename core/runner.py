"""Runs an algorithm twice over: timed runs without recording, then one recording run."""

from __future__ import annotations

import gc
import time

from core.problem import SearchProblem
from core.search import SearchAlgorithm, SearchResult
from core.trace import NullRecorder, TraceRecorder

# A single search on this map takes about 0.1 ms, close to timer noise, so the
# app repeats it until this much time has passed and reports the average.
DEFAULT_MIN_DURATION = 0.2
# The timed runs are split into batches and the fastest batch average is kept,
# as Python's timeit does: slower batches were interrupted by other programs.
_BATCHES = 5


def run_search(
    algorithm: SearchAlgorithm,
    problem: SearchProblem,
    timing_repeats: int = 1,
    min_duration: float = 0.0,
) -> SearchResult:
    """timing_repeats is the minimum number of timed runs; min_duration keeps
    repeating until that many seconds have passed. The average is reported."""
    if timing_repeats < 1:
        raise ValueError("timing_repeats must be at least 1")

    # Timed separately from recording: snapshotting the fringe every step costs
    # far more than the search itself and would hide real speed differences.
    null = NullRecorder()
    algorithm.search(problem, null)  # warm-up: first call pays one-off costs

    gc_was_enabled = gc.isenabled()
    gc.disable()  # a garbage-collection pause mid-run would distort a 0.1 ms timing
    try:
        best_average, total_runs = float("inf"), 0
        batches = _BATCHES if min_duration > 0 else 1
        for _ in range(batches):
            runs = 0
            started = time.perf_counter()
            while True:
                outcome = algorithm.search(problem, null)
                runs += 1
                elapsed = time.perf_counter() - started
                if runs >= timing_repeats and elapsed >= min_duration / batches:
                    break
            best_average = min(best_average, elapsed / runs)
            total_runs += runs
    finally:
        if gc_was_enabled:
            gc.enable()

    recorder = TraceRecorder()
    algorithm.search(problem, recorder)

    return SearchResult(
        algorithm=algorithm.name,
        path=outcome.path,
        cost=outcome.cost,
        elapsed_seconds=best_average,
        trace=recorder.trace,
        timing_runs=total_runs,
    )
