"""Replays a recorded Trace step by step.

The search is already finished when replay starts, so the timer delay and the
time a user waits between clicks never affect the measured run time.
"""

from __future__ import annotations

from PySide6.QtCore import QObject, QTimer, Signal

from core.trace import SearchStep, Trace


class TracePlayer(QObject):
    step_changed = Signal(int, object)   # index, SearchStep
    playing_changed = Signal(bool)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._trace: Trace | None = None
        self._index = -1
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance)
        self.set_delay(0.7)

    @property
    def index(self) -> int:
        return self._index

    @property
    def length(self) -> int:
        return len(self._trace) if self._trace else 0

    @property
    def is_playing(self) -> bool:
        return self._timer.isActive()

    def load(self, trace: Trace) -> None:
        self.pause()
        self._trace = trace
        self._index = -1
        self.go_to(0)

    def set_delay(self, seconds: float) -> None:
        self._timer.setInterval(int(seconds * 1000))

    def go_to(self, index: int) -> None:
        if not self._trace:
            return
        index = max(0, min(index, len(self._trace) - 1))
        if index != self._index:
            self._index = index
            self.step_changed.emit(index, self._trace[index])

    def next(self) -> None:
        self.go_to(self._index + 1)

    def previous(self) -> None:
        self.go_to(self._index - 1)

    def first(self) -> None:
        self.go_to(0)

    def last(self) -> None:
        self.pause()
        self.go_to(self.length - 1)

    def play(self) -> None:
        if not self._trace:
            return
        if self._index >= self.length - 1:
            self.go_to(0)  # replay from the start when already at the end
        self._timer.start()
        self.playing_changed.emit(True)

    def pause(self) -> None:
        if self._timer.isActive():
            self._timer.stop()
            self.playing_changed.emit(False)

    def toggle(self) -> None:
        self.pause() if self.is_playing else self.play()

    def _advance(self) -> None:
        self.next()
        if self._index >= self.length - 1:
            self.pause()

    def current(self) -> SearchStep | None:
        return self._trace[self._index] if self._trace and self._index >= 0 else None
