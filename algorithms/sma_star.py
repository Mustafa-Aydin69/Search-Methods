"""Simplified Memory-bounded A* (SMA*).

Works like A* but keeps at most `memory_limit` nodes in memory. Successors are
generated one at a time. When memory is full, the shallowest leaf with the
highest f is forgotten and its f value is stored in its parent, so the parent
knows how good that branch was and can regenerate it later if needed.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from core.heuristic import Heuristic
from core.problem import SearchProblem
from core.search import SearchAlgorithm, SearchOutcome
from core.trace import FringeEntry, FringeView, SearchStep, StepKind, StepRecorder

# Guards against endless forget/regenerate cycles on badly sized memory.
_MAX_ITERATIONS = 100_000


@dataclass(eq=False)
class _Node:
    state: str
    parent: _Node | None
    g: float
    f: float
    depth: int
    path: tuple[str, ...]
    pending: list[str]                                    # successors not generated yet
    children: list[_Node] = field(default_factory=list)  # successors in memory
    forgotten: dict[str, float] = field(default_factory=dict)  # dropped successor -> its f


class SMAStarSearch(SearchAlgorithm):
    name = "SMA*"
    description = "A* gibi çalışır, bellek dolunca en kötü yaprağı unutur · Fringe: sınırlı bellekteki f kuyruğu"

    def __init__(self, heuristic: Heuristic, memory_limit: int = 10) -> None:
        if memory_limit < 2:
            raise ValueError("memory_limit must be at least 2")
        self.heuristic = heuristic
        self.memory_limit = memory_limit

    def search(self, problem: SearchProblem, recorder: StepRecorder) -> SearchOutcome:
        graph, h, limit = problem.graph, self.heuristic, self.memory_limit

        def make(state: str, parent: _Node | None, g: float, f: float) -> _Node:
            path = (parent.path if parent else ()) + (state,)
            pending = [nb.name for nb in graph.neighbors(state) if nb.name not in path]
            return _Node(state, parent, g, f, len(path) - 1, path, pending)

        root = make(problem.start, None, 0.0, h(problem.start))
        open_nodes: list[_Node] = [root]
        used = 1

        def priority(n: _Node) -> tuple[float, int, str]:
            # Lowest f first; among equals the deepest, as in the original algorithm.
            return n.f, -n.depth, n.state

        def fringe() -> tuple[FringeView, ...]:
            entries = tuple(
                FringeEntry(n.state, {"g": n.g, "f": n.f, "derinlik": n.depth}, n.path)
                for n in sorted(open_nodes, key=priority)
            )
            return (FringeView("Kuyruk (bellekteki düğümler)", "f", entries),)

        def info() -> dict[str, str]:
            return {"Bellek": f"{used} / {limit}"}

        def backup(n: _Node | None) -> None:
            # Once all successors are known, a node is only as good as its best one.
            while n is not None and not n.pending:
                values = [c.f for c in n.children] + list(n.forgotten.values())
                best = min(values) if values else math.inf
                if best == n.f:
                    break
                n.f = best
                n = n.parent

        recorder.record(lambda: SearchStep(
            StepKind.START, f"Başlangıç düğümü {root.state} kuyruğa eklendi (f = {root.f:g}).",
            selected=root.state, fringes=fringe(), info=info(),
        ))

        for _ in range(_MAX_ITERATIONS):
            if not open_nodes:
                break
            best = min(open_nodes, key=priority)
            if math.isinf(best.f):
                break

            recorder.record(lambda: SearchStep(
                StepKind.SELECT, f"{best.state} seçildi (f = {best.f:g}).",
                selected=best.state, fringes=fringe(), path=best.path, info=info(),
            ))

            if problem.is_goal(best.state):
                recorder.record(lambda: SearchStep(
                    StepKind.GOAL, f"Hedef {best.state} bulundu. Maliyet: {best.g:g}",
                    selected=best.state, fringes=fringe(), path=best.path, info=info(),
                ))
                return SearchOutcome(best.path, best.g)

            # Free a slot before generating, so memory never goes above the limit.
            if used >= limit:
                leaves = [n for n in open_nodes if not n.children and n is not root and n is not best]
                if not leaves:
                    break
                worst = max(leaves, key=lambda n: (n.f, -n.depth, n.state))
                parent = worst.parent
                parent.children.remove(worst)
                parent.forgotten[worst.state] = worst.f
                open_nodes.remove(worst)
                if parent not in open_nodes:
                    open_nodes.append(parent)
                used -= 1
                backup(parent)
                recorder.record(lambda: SearchStep(
                    StepKind.FORGET,
                    f"Bellek dolu: {worst.state} unutuldu, f = {worst.f:g} değeri {parent.state} düğümünde saklandı.",
                    selected=worst.state, fringes=fringe(), info=info(),
                ))

            # Next successor: a new one first, otherwise the best forgotten one.
            if best.pending:
                state = best.pending.pop(0)
                g = best.g + graph.cost(best.state, state)
                f = max(best.f, g + h(state))
                regenerated = False
            else:
                state = min(best.forgotten, key=best.forgotten.get)
                g = best.g + graph.cost(best.state, state)
                f = best.forgotten.pop(state)
                regenerated = True

            child = make(state, best, g, f)
            # At maximum depth the node can never be extended within memory.
            if not problem.is_goal(state) and (child.depth >= limit - 1 or not child.pending):
                child.f = math.inf
            best.children.append(child)
            open_nodes.append(child)
            used += 1

            if not best.pending and not best.forgotten:
                open_nodes.remove(best)
            backup(best)

            verb = "yeniden üretildi" if regenerated else "üretildi"
            recorder.record(lambda: SearchStep(
                StepKind.EXPAND, f"{best.state} için ardıl {state} {verb} (f = {child.f:g}).",
                selected=best.state, successors=(state,), fringes=fringe(), path=best.path, info=info(),
            ))

        recorder.record(lambda: SearchStep(
            StepKind.NO_SOLUTION, f"{limit} düğümlük bellekle hedefe ulaşılamadı.",
            fringes=fringe(), info=info(),
        ))
        return SearchOutcome.no_solution()
