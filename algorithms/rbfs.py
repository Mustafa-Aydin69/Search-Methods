"""Recursive Best-First Search (RBFS).

Follows the best successor recursively while its f stays under f_limit, the f
of the best alternative anywhere above it. When the current branch gets worse
than that alternative, the recursion unwinds, remembers the branch's new f and
continues with the alternative. Memory use is linear in the depth.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from core.heuristic import Heuristic
from core.problem import SearchProblem
from core.search import SearchAlgorithm, SearchOutcome
from core.trace import FringeEntry, FringeView, SearchStep, StepKind, StepRecorder


@dataclass
class _Successor:
    name: str
    g: float
    f: float


@dataclass
class _Frame:
    node: str
    path: tuple[str, ...]
    f: float
    f_limit: float
    successors: list[_Successor] = field(default_factory=list)
    exploring: str | None = None


class RecursiveBestFirstSearch(SearchAlgorithm):
    name = "RBFS"
    description = "Özyinelemeli ilerler, en iyi alternatifi aklında tutup gerekirse geri döner · Fringe: arama yığını + f_limit"

    def __init__(self, heuristic: Heuristic) -> None:
        self.heuristic = heuristic

    def search(self, problem: SearchProblem, recorder: StepRecorder) -> SearchOutcome:
        graph, h = problem.graph, self.heuristic
        frames: list[_Frame] = []

        def fringe() -> tuple[FringeView, ...]:
            stack = tuple(
                FringeEntry(fr.node, {"f": fr.f, "f_limit": fr.f_limit}, fr.path)
                for fr in reversed(frames)
            )
            alternatives = sorted(
                (FringeEntry(s.name, {"g": s.g, "f": s.f}, fr.path + (s.name,))
                 for fr in frames for s in fr.successors if s.name != fr.exploring),
                key=lambda e: (e.values["f"], e.node),
            )
            return (
                FringeView("Arama yığını (üstten alta)", "f_limit", stack),
                FringeView("Bekleyen alternatifler", "f", tuple(alternatives)),
            )

        def fmt(x: float) -> str:
            return "∞" if math.isinf(x) else f"{x:g}"

        def rbfs(node: str, path: tuple[str, ...], g: float, f: float, f_limit: float):
            frame = _Frame(node, path, f, f_limit)
            frames.append(frame)
            recorder.record(lambda: SearchStep(
                StepKind.SELECT, f"{node} açıldı (f = {fmt(f)}, f_limit = {fmt(f_limit)}).",
                selected=node, fringes=fringe(), path=path,
            ))

            if problem.is_goal(node):
                recorder.record(lambda: SearchStep(
                    StepKind.GOAL, f"Hedef {node} bulundu. Maliyet: {g:g}",
                    selected=node, fringes=fringe(), path=path,
                ))
                return path, g, f

            for nb in graph.neighbors(node):
                if nb.name in path:
                    continue
                child_g = g + nb.cost
                # A child is never better than its parent's (possibly backed-up) f.
                frame.successors.append(_Successor(nb.name, child_g, max(child_g + h(nb.name), f)))

            recorder.record(lambda: SearchStep(
                StepKind.EXPAND,
                f"{node} genişletildi: " + (", ".join(f"{s.name} (f = {fmt(s.f)})" for s in frame.successors)
                                            or "ardıl yok") + ".",
                selected=node, successors=tuple(s.name for s in frame.successors), fringes=fringe(), path=path,
            ))

            if not frame.successors:
                frames.pop()
                recorder.record(lambda: SearchStep(
                    StepKind.BACKTRACK, f"{node} çıkmaz yol: f = ∞ olarak geri dönülüyor.",
                    selected=node, fringes=fringe(), path=path[:-1],
                ))
                return None, None, math.inf

            while True:
                frame.successors.sort(key=lambda s: (s.f, s.name))
                best = frame.successors[0]
                # The isinf check matters: with f_limit = ∞, "∞ > ∞" is False and
                # a branch of dead ends would be retried forever.
                if best.f > f_limit or math.isinf(best.f):
                    frames.pop()
                    recorder.record(lambda: SearchStep(
                        StepKind.BACKTRACK,
                        f"En iyi ardıl {best.name} (f = {fmt(best.f)}) f_limit = {fmt(f_limit)} değerini aşıyor: "
                        f"{node} için f = {fmt(best.f)} hatırlanıp geri dönülüyor.",
                        selected=node, fringes=fringe(), path=path[:-1],
                    ))
                    return None, None, best.f

                alternative = frame.successors[1].f if len(frame.successors) > 1 else math.inf
                frame.exploring = best.name
                found, cost, best.f = rbfs(
                    best.name, path + (best.name,), best.g, best.f, min(f_limit, alternative),
                )
                frame.exploring = None
                if found is not None:
                    return found, cost, best.f

        found, cost, _ = rbfs(problem.start, (problem.start,), 0.0, h(problem.start), math.inf)
        if found is None:
            recorder.record(lambda: SearchStep(
                StepKind.NO_SOLUTION, "Tüm dallar denendi: hedefe giden yol yok.",
            ))
            return SearchOutcome.no_solution()
        return SearchOutcome(found, cost)
