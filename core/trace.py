"""Step-by-step record of a search run, replayed later by the UI.

Algorithms describe each step with these plain data classes and never touch the
UI. The UI replays the finished Trace, so animation delays and the time a user
spends between steps never reach the algorithm's measured run time.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from enum import Enum


class StepKind(Enum):
    START = "start"              # start node put on the fringe
    SELECT = "select"            # node taken from the fringe
    EXPAND = "expand"            # successors generated and examined
    NEW_ITERATION = "iteration"  # IDS depth limit raised
    FORGET = "forget"            # SMA* dropped a node to free memory
    BACKTRACK = "backtrack"      # RBFS returned to a better alternative
    GOAL = "goal"                # goal reached
    NO_SOLUTION = "no_solution"  # fringe exhausted


@dataclass(frozen=True)
class FringeEntry:
    node: str
    # Values the algorithm orders by, e.g. {"g": 140} or {"g": 140, "h": 253, "f": 393}.
    values: dict[str, float] = field(default_factory=dict)
    path: tuple[str, ...] = ()


@dataclass(frozen=True)
class FringeView:
    """One list shown in the fringe panel, already in the order the algorithm uses."""

    title: str
    order_by: str
    entries: tuple[FringeEntry, ...]


@dataclass(frozen=True)
class SearchStep:
    kind: StepKind
    message: str
    selected: str | None = None
    successors: tuple[str, ...] = ()
    # Usually one view; BDS shows forward and backward, RBFS shows stack and alternatives.
    fringes: tuple[FringeView, ...] = ()
    closed: tuple[str, ...] = ()
    path: tuple[str, ...] = ()
    # Algorithm-specific extras for display, e.g. {"Derinlik sınırı": "2"}.
    info: dict[str, str] = field(default_factory=dict)


class Trace:
    def __init__(self) -> None:
        self._steps: list[SearchStep] = []

    def append(self, step: SearchStep) -> None:
        self._steps.append(step)

    def __len__(self) -> int:
        return len(self._steps)

    def __getitem__(self, index: int) -> SearchStep:
        return self._steps[index]

    def __iter__(self) -> Iterator[SearchStep]:
        return iter(self._steps)


class StepRecorder(ABC):
    """Algorithms report steps here; the factory is only called when recording is on."""

    @abstractmethod
    def record(self, make_step: Callable[[], SearchStep]) -> None: ...


class TraceRecorder(StepRecorder):
    def __init__(self) -> None:
        self.trace = Trace()

    def record(self, make_step: Callable[[], SearchStep]) -> None:
        self.trace.append(make_step())


class NullRecorder(StepRecorder):
    """Used for the timed run: building fringe snapshots would distort the measurement."""

    def record(self, make_step: Callable[[], SearchStep]) -> None:
        pass
