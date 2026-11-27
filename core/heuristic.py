"""Heuristic functions: an estimate of the remaining cost from a node to the goal.

A*, SMA* and RBFS depend on the Heuristic abstraction, not on a concrete table,
so the assignment's "same heuristic for all three" rule is met by passing them
one shared instance.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class Heuristic(ABC):
    name: str

    @abstractmethod
    def __call__(self, node: str) -> float: ...


class TableHeuristic(Heuristic):
    """Looks the estimate up in a precomputed table, e.g. straight-line distances."""

    def __init__(self, name: str, values: dict[str, float]) -> None:
        self.name = name
        self._values = dict(values)

    def __call__(self, node: str) -> float:
        try:
            return self._values[node]
        except KeyError:
            raise KeyError(f"No heuristic value for node: {node}") from None
