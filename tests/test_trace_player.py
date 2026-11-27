import pytest
from PySide6.QtCore import QCoreApplication

from core.trace import SearchStep, StepKind, Trace
from ui.trace_player import TracePlayer


@pytest.fixture(scope="module", autouse=True)
def qt_app():
    return QCoreApplication.instance() or QCoreApplication([])


def _trace(n):
    t = Trace()
    for i in range(n):
        t.append(SearchStep(StepKind.SELECT, f"step {i}"))
    return t


def test_load_shows_first_step():
    p = TracePlayer()
    seen = []
    p.step_changed.connect(lambda i, s: seen.append(i))
    p.load(_trace(3))
    assert seen == [0]


def test_navigation_is_clamped():
    p = TracePlayer()
    p.load(_trace(3))
    p.previous()
    assert p.index == 0
    p.last()
    p.next()
    assert p.index == 2


def test_auto_play_stops_at_end():
    p = TracePlayer()
    p.load(_trace(3))
    p.play()
    assert p.is_playing
    p._advance()
    p._advance()
    assert p.index == 2 and not p.is_playing


def test_play_at_end_restarts():
    p = TracePlayer()
    p.load(_trace(3))
    p.last()
    p.play()
    assert p.index == 0
    p.pause()
