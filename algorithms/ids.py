"""Iterative Deepening Search: depth-limited DFS with limit 0, 1, 2, ...

Finds the path with the fewest steps, not necessarily the cheapest one.
"""

from __future__ import annotations

from core.problem import SearchProblem
from core.search import SearchAlgorithm, SearchOutcome, path_cost
from core.trace import FringeEntry, FringeView, SearchStep, StepKind, StepRecorder


class IterativeDeepeningSearch(SearchAlgorithm):
    name = "IDS"
    description = "Derinlik sınırını 0, 1, 2… artırarak derinlemesine arar · Fringe: yığın (LIFO)"

    def search(self, problem: SearchProblem, recorder: StepRecorder) -> SearchOutcome:
        graph = problem.graph
        # A simple path can never be longer than the number of nodes.
        for limit in range(len(graph.nodes)):
            recorder.record(lambda: SearchStep(
                StepKind.NEW_ITERATION, f"Yeni tur: derinlik sınırı {limit}.",
                selected=problem.start, info={"Derinlik sınırı": str(limit)},
            ))
            path, cut_off = self._depth_limited(problem, limit, recorder)
            if path is not None:
                return SearchOutcome(path, path_cost(graph, path))
            if not cut_off:
                # Nothing was pruned by the limit, so a deeper limit cannot help.
                break

        recorder.record(lambda: SearchStep(
            StepKind.NO_SOLUTION, "Tüm derinlikler denendi: hedefe giden yol yok.",
        ))
        return SearchOutcome.no_solution()

    def _depth_limited(
        self, problem: SearchProblem, limit: int, recorder: StepRecorder,
    ) -> tuple[tuple[str, ...] | None, bool]:
        graph = problem.graph
        info = {"Derinlik sınırı": str(limit)}
        # Top of the stack is the end of the list.
        stack: list[tuple[str, ...]] = [(problem.start,)]
        cut_off = False

        def fringe() -> tuple[FringeView, ...]:
            entries = tuple(
                FringeEntry(p[-1], {"derinlik": len(p) - 1}, p) for p in reversed(stack)
            )
            return (FringeView("Yığın (üstten alta)", "derinlik", entries),)

        while stack:
            path = stack.pop()
            node, depth = path[-1], len(path) - 1

            recorder.record(lambda: SearchStep(
                StepKind.SELECT, f"{node} yığından alındı (derinlik {depth}).",
                selected=node, fringes=fringe(), path=path, info=info,
            ))

            if problem.is_goal(node):
                recorder.record(lambda: SearchStep(
                    StepKind.GOAL,
                    f"Hedef {node} bulundu (derinlik {depth}). Maliyet: {path_cost(graph, path):g}",
                    selected=node, fringes=fringe(), path=path, info=info,
                ))
                return path, cut_off

            # Skip nodes already on this path so the search never walks in circles.
            children = [nb.name for nb in graph.neighbors(node) if nb.name not in path]
            if depth == limit:
                if children:
                    cut_off = True
                recorder.record(lambda: SearchStep(
                    StepKind.EXPAND, f"{node} derinlik sınırında: ardılları açılmadı.",
                    selected=node, successors=tuple(children), fringes=fringe(), path=path, info=info,
                ))
                continue

            # Reverse push so the alphabetically first child is popped first.
            for child in reversed(children):
                stack.append(path + (child,))
            message = (f"{node} genişletildi: {', '.join(children)} yığına eklendi."
                       if children else f"{node} için yeni ardıl yok.")
            recorder.record(lambda: SearchStep(
                StepKind.EXPAND, message,
                selected=node, successors=tuple(children), fringes=fringe(), path=path, info=info,
            ))

        return None, cut_off
