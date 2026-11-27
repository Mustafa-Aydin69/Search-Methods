"""The search problem every algorithm receives: one graph, one start, one goal."""

from __future__ import annotations

from dataclasses import dataclass

from core.graph import Graph


@dataclass(frozen=True)
class SearchProblem:
    graph: Graph
    start: str
    goal: str

    def __post_init__(self) -> None:
        for role, node in (("start", self.start), ("goal", self.goal)):
            if not self.graph.has_node(node):
                raise ValueError(f"{role} node is not in the graph: {node}")

    def is_goal(self, node: str) -> bool:
        return node == self.goal
