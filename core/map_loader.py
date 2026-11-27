"""Reads a map JSON file into a SearchProblem plus its heuristic table."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from core.graph import Graph
from core.problem import SearchProblem


@dataclass(frozen=True)
class MapData:
    name: str
    problem: SearchProblem
    straight_line_distance: dict[str, float]


def load_map(path: str | Path) -> MapData:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))

    graph = Graph()
    for city, (x, y) in raw["cities"].items():
        graph.add_node(city, (float(x), float(y)))
    for a, b, cost in raw["roads"]:
        graph.add_edge(a, b, float(cost))

    distances = {city: float(d) for city, d in raw["straight_line_distance_to_goal"].items()}
    missing = set(graph.nodes) - set(distances)
    if missing:
        raise ValueError(f"Heuristic value missing for: {sorted(missing)}")

    return MapData(
        name=raw["name"],
        problem=SearchProblem(graph, raw["start"], raw["goal"]),
        straight_line_distance=distances,
    )
