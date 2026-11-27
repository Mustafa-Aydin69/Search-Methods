"""A* search: UCS ordered by f(n) = g(n) + h(n) instead of g(n)."""

from __future__ import annotations

from algorithms.ucs import UniformCostSearch
from core.heuristic import Heuristic


class AStarSearch(UniformCostSearch):
    name = "A*"
    description = "Gelinen maliyet + hedefe kalan tahmini en küçük olanı açar · Fringe: f = g + h öncelik kuyruğu"
    order_by = "f"

    def __init__(self, heuristic: Heuristic) -> None:
        self.heuristic = heuristic

    def _values(self, node: str, g: float) -> dict[str, float]:
        h = self.heuristic(node)
        return {"g": g, "h": h, "f": g + h}
