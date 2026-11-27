"""Uniform Cost Search: always expands the fringe node with the lowest path cost g(n)."""

from __future__ import annotations

import heapq

from core.problem import SearchProblem
from core.search import SearchAlgorithm, SearchOutcome
from core.trace import FringeEntry, FringeView, SearchStep, StepKind, StepRecorder


class UniformCostSearch(SearchAlgorithm):
    name = "UCS"
    description = "Başlangıçtan en az maliyetle ulaşılan düğümü açar · Fringe: g(n) öncelik kuyruğu"
    fringe_title = "Öncelik kuyruğu"
    order_by = "g"

    def _values(self, node: str, g: float) -> dict[str, float]:
        """Values shown in the fringe; the one named by order_by decides priority.

        Subclasses override this to change the ordering (A* adds h and f)."""
        return {"g": g}

    def search(self, problem: SearchProblem, recorder: StepRecorder) -> SearchOutcome:
        graph = problem.graph
        start = problem.start

        best_g: dict[str, float] = {start: 0.0}
        parent: dict[str, str | None] = {start: None}
        heap: list[tuple[float, str]] = [(self._values(start, 0.0)[self.order_by], start)]
        closed: list[str] = []
        closed_set: set[str] = set()

        def path_to(node: str) -> tuple[str, ...]:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return tuple(reversed(path))

        def fringe() -> tuple[FringeView, ...]:
            entries = sorted(
                (FringeEntry(n, self._values(n, g), path_to(n)) for n, g in best_g.items() if n not in closed_set),
                key=lambda e: (e.values[self.order_by], e.node),
            )
            return (FringeView(self.fringe_title, self.order_by, tuple(entries)),)

        recorder.record(lambda: SearchStep(
            StepKind.START, f"Başlangıç düğümü {start} fringe'e eklendi.", selected=start, fringes=fringe(),
        ))

        while heap:
            priority, node = heapq.heappop(heap)
            # Stale entry: the node was closed or reached later by a cheaper path.
            if node in closed_set or priority != self._values(node, best_g[node])[self.order_by]:
                continue
            closed.append(node)
            closed_set.add(node)
            g = best_g[node]

            recorder.record(lambda: SearchStep(
                StepKind.SELECT,
                f"{node} seçildi ({self.order_by} = {self._values(node, g)[self.order_by]:g}).",
                selected=node, fringes=fringe(), closed=tuple(closed), path=path_to(node),
            ))

            if problem.is_goal(node):
                path = path_to(node)
                recorder.record(lambda: SearchStep(
                    StepKind.GOAL, f"Hedef {node} bulundu. Maliyet: {g:g}",
                    selected=node, fringes=fringe(), closed=tuple(closed), path=path,
                ))
                return SearchOutcome(path, g)

            examined, notes = [], []
            for nb in graph.neighbors(node):
                examined.append(nb.name)
                new_g = g + nb.cost
                if nb.name in closed_set:
                    notes.append(f"{nb.name} zaten açıldı")
                elif nb.name not in best_g or new_g < best_g[nb.name]:
                    action = "eklendi" if nb.name not in best_g else "daha ucuz yolla güncellendi"
                    best_g[nb.name] = new_g
                    parent[nb.name] = node
                    heapq.heappush(heap, (self._values(nb.name, new_g)[self.order_by], nb.name))
                    notes.append(f"{nb.name} {action} (g = {new_g:g})")
                else:
                    notes.append(f"{nb.name} fringe'te daha ucuz (g = {best_g[nb.name]:g})")

            recorder.record(lambda: SearchStep(
                StepKind.EXPAND, f"{node} genişletildi: " + "; ".join(notes) + ".",
                selected=node, successors=tuple(examined), fringes=fringe(),
                closed=tuple(closed), path=path_to(node),
            ))

        recorder.record(lambda: SearchStep(
            StepKind.NO_SOLUTION, "Fringe boşaldı: hedefe giden yol yok.", closed=tuple(closed),
        ))
        return SearchOutcome.no_solution()
