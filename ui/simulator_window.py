"""Simulator screen: map and player on the left, fringe on the right, results below."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox, QHBoxLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

from core.map_loader import MapData
from core.trace import SearchStep, Trace
from ui.fringe_panel import FringePanel
from ui.map_view import MapLegend, MapView
from ui.player_controls import PlayerControls
from ui.trace_player import TracePlayer
from ui.widgets import Card


class SimulatorWindow(QMainWindow):
    def __init__(self, map_data: MapData) -> None:
        super().__init__()
        self.map_data = map_data
        problem = map_data.problem
        self.setWindowTitle("Arama Algoritmaları Simülatörü")
        self.resize(1360, 860)

        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(20, 16, 20, 20)
        layout.setSpacing(14)

        layout.addLayout(self._build_header())

        middle = QHBoxLayout()
        middle.setSpacing(14)
        self.map_card = Card(f"Harita · {map_data.name} ({problem.start} → {problem.goal})")
        self.map_view = MapView(problem.graph, problem.start, problem.goal, map_data.straight_line_distance)
        self.map_card.body.addWidget(self.map_view, 1)
        self.map_card.body.addWidget(MapLegend())

        self.player = TracePlayer(self)
        self.controls = PlayerControls(self.player)
        self.map_card.body.addWidget(self.controls)
        self.player.step_changed.connect(self._on_step)
        self.fringe_card = Card("Fringe")
        self.fringe_panel = FringePanel()
        self.fringe_card.body.addWidget(self.fringe_panel, 1)
        middle.addWidget(self.map_card, 7)
        middle.addWidget(self.fringe_card, 4)
        layout.addLayout(middle, 1)

        bottom = QHBoxLayout()
        bottom.setSpacing(14)
        self.result_card = Card("Algoritma çıktısı")
        self.comparison_card = Card("Toplu karşılaştırma (BDS hariç)")
        bottom.addWidget(self.result_card, 4)
        bottom.addWidget(self.comparison_card, 7)
        layout.addLayout(bottom)

    def _build_header(self) -> QVBoxLayout:
        header = QVBoxLayout()
        header.setSpacing(4)

        row = QHBoxLayout()
        title = QLabel("Arama Algoritmaları")
        title.setObjectName("appTitle")
        row.addWidget(title)
        row.addStretch(1)

        self.algorithm_combo = QComboBox()
        row.addWidget(self.algorithm_combo)
        self.run_all_button = QPushButton("Tümünü çalıştır ve karşılaştır")
        self.run_all_button.setObjectName("primary")
        row.addWidget(self.run_all_button)
        header.addLayout(row)

        self.description_label = QLabel("")
        self.description_label.setObjectName("muted")
        header.addWidget(self.description_label)
        return header

    def load_trace(self, trace: Trace) -> None:
        self.player.load(trace)

    def _on_step(self, index: int, step: SearchStep) -> None:
        self.map_view.show_step(step)
        self.fringe_panel.show_step(step)
