"""Bidirectional Search: one uniform-cost search from the start, one from the goal.

Each turn expands the side whose cheapest fringe node is cheaper. The search
stops once no path through the remaining fringes can beat the best meeting
found so far (top_forward + top_backward >= best), which keeps the result optimal.
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field

from core.problem import SearchProblem
from core.search import SearchAlgorithm, SearchOutcome
from core.trace import FringeEntry, FringeView, SearchStep, StepKind, StepRecorder


@dataclass
class _Side:
    label: str
    root: str
    best_g: dict[str, float] = field(default_factory=dict)
    parent: dict[str, str | None] = field(default_factory=dict)
    heap: list[tuple[float, str]] = field(default_factory=list)
    closed: set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        self.best_g[self.root] = 0.0
        self.parent[self.root] = None
        self.heap.append((0.0, self.root))

    def top(self) -> float:
        """Cheapest live fringe cost, dropping stale heap entries first."""
        while self.heap and (self.heap[0][1] in self.closed
                             or self.heap[0][0] != self.best_g[self.heap[0][1]]):
            heapq.heappop(self.heap)
        return self.heap[0][0] if self.heap else math.inf

    def chain(self, node: str) -> list[str]:
        """Nodes from `node` back to this side's root."""
        out = []
        while node is not None:
            out.append(node)
            node = self.parent[node]
        return out

    def view(self) -> FringeView:
        entries = sorted(
            (FringeEntry(n, {"g": g}, tuple(reversed(self.chain(n))))
             for n, g in self.best_g.items() if n not in self.closed),
            key=lambda e: (e.values["g"], e.node),
        )
        return FringeView(self.label, "g", tuple(entries))


class BidirectionalSearch(SearchAlgorithm):
    name = "BDS"
    description = "Biri başlangıçtan, biri hedeften iki arama ortada buluşur · Fringe: ileri ve geri iki kuyruk"

    def search(self, problem: SearchProblem, recorder: StepRecorder) -> SearchOutcome:
        graph = problem.graph
        if problem.start == problem.goal:
            return SearchOutcome((problem.start,), 0.0)

        fwd = _Side(f"İleri fringe ({problem.start} →)", problem.start)
        bwd = _Side(f"Geri fringe (← {problem.goal})", problem.goal)
        best_cost, meeting = math.inf, None

        def fringes() -> tuple[FringeView, ...]:
            return fwd.view(), bwd.view()

        def closed() -> tuple[str, ...]:
            return tuple(sorted(fwd.closed | bwd.closed))

        def info() -> dict[str, str]:
            return {"En iyi buluşma": f"{meeting} ({best_cost:g})" if meeting else "henüz yok"}

        recorder.record(lambda: SearchStep(
            StepKind.START, f"{problem.start} ileri, {problem.goal} geri fringe'e eklendi.",
            selected=problem.start, fringes=fringes(), info=info(),
        ))

        while True:
            top_f, top_b = fwd.top(), bwd.top()
            if math.isinf(top_f) or math.isinf(top_b) or top_f + top_b >= best_cost:
                break

            side, other = (fwd, bwd) if top_f <= top_b else (bwd, fwd)
            g, node = heapq.heappop(side.heap)
            side.closed.add(node)
            direction = "İleri" if side is fwd else "Geri"

            recorder.record(lambda: SearchStep(
                StepKind.SELECT, f"{direction} arama {node} düğümünü seçti (g = {g:g}).",
                selected=node, fringes=fringes(), closed=closed(), info=info(),
            ))

            examined, notes = [], []
            for nb in graph.neighbors(node):
                examined.append(nb.name)
                new_g = g + nb.cost
                if nb.name in side.closed:
                    continue
                if nb.name not in side.best_g or new_g < side.best_g[nb.name]:
                    side.best_g[nb.name] = new_g
                    side.parent[nb.name] = node
                    heapq.heappush(side.heap, (new_g, nb.name))
                    notes.append(f"{nb.name} (g = {new_g:g})")
                if nb.name in other.best_g:
                    candidate = side.best_g[nb.name] + other.best_g[nb.name]
                    if candidate < best_cost:
                        best_cost, meeting = candidate, nb.name
                        notes.append(f"{nb.name} iki aramada da var, toplam {candidate:g}")

            recorder.record(lambda: SearchStep(
                StepKind.EXPAND,
                f"{direction} arama {node} düğümünü genişletti: " + ("; ".join(notes) or "yeni ardıl yok") + ".",
                selected=node, successors=tuple(examined), fringes=fringes(), closed=closed(), info=info(),
            ))

        if meeting is None:
            recorder.record(lambda: SearchStep(
                StepKind.NO_SOLUTION, "Aramalar buluşamadı: hedefe giden yol yok.",
                fringes=fringes(), closed=closed(),
            ))
            return SearchOutcome.no_solution()

        path = tuple(reversed(fwd.chain(meeting))) + tuple(bwd.chain(meeting)[1:])
        recorder.record(lambda: SearchStep(
            StepKind.GOAL, f"Aramalar {meeting} düğümünde buluştu. Maliyet: {best_cost:g}",
            selected=meeting, fringes=fringes(), closed=closed(), path=path, info=info(),
        ))
        return SearchOutcome(path, best_cost)
