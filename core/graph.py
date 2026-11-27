"""Undirected weighted graph used by every search algorithm."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Neighbor:
    name: str
    cost: float


class Graph:
    def __init__(self) -> None:
        self._adjacency: dict[str, dict[str, float]] = {}
        self._positions: dict[str, tuple[float, float]] = {}

    def add_node(self, name: str, position: tuple[float, float] = (0.0, 0.0)) -> None:
        if name in self._adjacency:
            raise ValueError(f"Node already exists: {name}")
        self._adjacency[name] = {}
        self._positions[name] = position

    def add_edge(self, a: str, b: str, cost: float) -> None:
        for node in (a, b):
            if node not in self._adjacency:
                raise KeyError(f"Unknown node: {node}")
        if cost < 0:
            raise ValueError(f"Edge cost must be non-negative: {a}-{b} = {cost}")
        self._adjacency[a][b] = cost
        self._adjacency[b][a] = cost

    @property
    def nodes(self) -> list[str]:
        return sorted(self._adjacency)

    def has_node(self, name: str) -> bool:
        return name in self._adjacency

    def neighbors(self, name: str) -> list[Neighbor]:
        # Alphabetical order keeps tie-breaking identical across algorithms and runs,
        # so the step-by-step traces are reproducible.
        return [Neighbor(n, c) for n, c in sorted(self._adjacency[name].items())]

    def cost(self, a: str, b: str) -> float:
        return self._adjacency[a][b]

    def position(self, name: str) -> tuple[float, float]:
        return self._positions[name]

    def edges(self) -> list[tuple[str, str, float]]:
        """Each undirected edge once, as (a, b, cost) with a < b."""
        return [
            (a, b, cost)
            for a, targets in sorted(self._adjacency.items())
            for b, cost in sorted(targets.items())
            if a < b
        ]
