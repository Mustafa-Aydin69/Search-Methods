"""Builds the six algorithms in menu order, wired to one shared heuristic."""

from __future__ import annotations

from algorithms.astar import AStarSearch
from algorithms.bds import BidirectionalSearch
from algorithms.ids import IterativeDeepeningSearch
from algorithms.rbfs import RecursiveBestFirstSearch
from algorithms.sma_star import SMAStarSearch
from algorithms.ucs import UniformCostSearch
from core.heuristic import Heuristic
from core.search import SearchAlgorithm


def create_algorithms(heuristic: Heuristic, sma_memory_limit: int = 10) -> list[SearchAlgorithm]:
    return [
        UniformCostSearch(),
        IterativeDeepeningSearch(),
        BidirectionalSearch(),
        AStarSearch(heuristic),
        SMAStarSearch(heuristic, memory_limit=sma_memory_limit),
        RecursiveBestFirstSearch(heuristic),
    ]
