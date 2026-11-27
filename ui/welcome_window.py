"""Welcome screen: headline, two buttons and a looping live A* run on the real map."""

from __future__ import annotations

from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

from core.map_loader import MapData
from core.runner import run_search
from core.search import SearchAlgorithm
from core.trace import SearchStep
from ui import theme
from ui.fringe_panel import format_value
from ui.map_view import MapView
from ui.widgets import Card

_STEP_MS = 1100
_HOLD_STEPS_AT_END = 3  # keep the found path on screen a little longer


class WelcomeWindow(QMainWindow):
    open_simulator = Signal()
    show_how_it_works = Signal()

    def __init__(self, map_data: MapData, demo: SearchAlgorithm) -> None:
        super().__init__()
        problem = map_data.problem
        self.setWindowTitle("Arama Algoritmaları")
        self.resize(1280, 760)

        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(48, 40, 48, 40)
        layout.setSpacing(40)

        left = QVBoxLayout()
        left.setSpacing(18)
        left.addStretch(1)
        eyebrow = QLabel(f"ROMANYA HARİTASI · {problem.start.upper()} → {problem.goal.upper()}")
        eyebrow.setObjectName("cardTitle")
        title = QLabel(f"AYNI YOL,<br><span style='color:{theme.ROUTE}'>ALTI</span> FARKLI<br>ARAYIŞ.")
        title.setObjectName("heroTitle")
        lede = QLabel("Altı arama algoritmasını aynı harita üzerinde adım adım izle. "
                      "Hangi şehrin seçildiğini, fringe'te kimin beklediğini ve sonunda "
                      "<b>hangi yolun kaça mal olduğunu</b> gör.")
        lede.setObjectName("lede")
        lede.setWordWrap(True)

        buttons = QHBoxLayout()
        buttons.setSpacing(12)
        self.open_button = QPushButton("Simülatörü aç  →")
        self.open_button.setObjectName("primary")
        self.how_button = QPushButton("Nasıl çalışır?")
        for b in (self.open_button, self.how_button):
            b.setMinimumHeight(48)
            buttons.addWidget(b)
        buttons.addStretch(1)
        self.open_button.clicked.connect(self.open_simulator)
        self.how_button.clicked.connect(self.show_how_it_works)

        for w in (eyebrow, title, lede):
            left.addWidget(w)
        left.addSpacing(8)
        left.addLayout(buttons)
        left.addStretch(1)

        self.demo_card = Card("")
        # Set directly: Card upper-cases titles, which would turn f(n) into F(N).
        self.demo_card.title_label.setText(f"CANLI ÖRNEK: {demo.name} · f(n) = g(n) + h(n)")
        self.map_view = MapView(problem.graph, problem.start, problem.goal, map_data.straight_line_distance)
        self.step_label = QLabel()
        self.step_label.setStyleSheet("font-weight: 600;")
        self.fringe_label = QLabel()
        self.fringe_label.setObjectName("mono")
        self.fringe_label.setWordWrap(True)
        self.demo_card.body.addWidget(self.map_view, 1)
        self.demo_card.body.addWidget(self.step_label)
        self.demo_card.body.addWidget(self.fringe_label)

        layout.addLayout(left, 5)
        layout.addWidget(self.demo_card, 7)

        # The demo only replays a recorded trace; its timing is irrelevant here.
        self._trace = run_search(demo, problem).trace
        self._tick = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance)
        self._show(0)
        self._timer.start(_STEP_MS)

    def _advance(self) -> None:
        self._tick = (self._tick + 1) % (len(self._trace) + _HOLD_STEPS_AT_END)
        if self._tick < len(self._trace):
            self._show(self._tick)

    def _show(self, index: int) -> None:
        step: SearchStep = self._trace[index]
        self.map_view.show_step(step)
        self.step_label.setText(f"Adım {index + 1} / {len(self._trace)} · {step.message}")
        entries = step.fringes[0].entries[:6] if step.fringes else ()
        self.fringe_label.setText(
            "Fringe: " + ("  ".join(f"{e.node} {format_value(e.values.get('f', 0))}" for e in entries) or "—"))

    def closeEvent(self, event) -> None:  # noqa: N802 (Qt naming)
        self._timer.stop()
        super().closeEvent(event)
