"""Simulator screen: map and player on the left, fringe on the right, results below."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox, QHBoxLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

from core.comparison import run_comparison
from core.map_loader import MapData
from core.runner import DEFAULT_MIN_DURATION, run_search
from core.search import SearchAlgorithm, SearchResult
from core.trace import SearchStep, Trace
from ui.comparison_table import ComparisonTable
from ui.fringe_panel import FringePanel
from ui.map_view import MapLegend, MapView
from ui.player_controls import PlayerControls
from ui.result_panel import ResultPanel
from ui.trace_player import TracePlayer
from ui.widgets import Card


class SimulatorWindow(QMainWindow):
    def __init__(self, map_data: MapData, algorithms: list[SearchAlgorithm]) -> None:
        super().__init__()
        self.map_data = map_data
        self.algorithms = algorithms
        self.results: dict[str, SearchResult] = {}
        self.current: SearchResult | None = None
        self.comparison_results: list[SearchResult] = []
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
        self.result_panel = ResultPanel()
        self.result_card.body.addWidget(self.result_panel)
        self.result_card.body.addStretch(1)
        self.comparison_card = Card("Toplu karşılaştırma (BDS hariç)")
        self.comparison_hint = QLabel("Tablo, \"Tümünü çalıştır ve karşılaştır\" ile beş algoritma bitince dolar.")
        self.comparison_hint.setObjectName("muted")
        self.comparison_table = ComparisonTable()
        self.comparison_card.body.addWidget(self.comparison_hint)
        self.comparison_card.body.addWidget(self.comparison_table, 1)
        for card in (self.result_card, self.comparison_card):
            card.setMinimumHeight(210)
        bottom.addWidget(self.result_card, 4)
        bottom.addWidget(self.comparison_card, 7)
        layout.addLayout(bottom)

        for algo in algorithms:
            self.algorithm_combo.addItem(algo.name)
        self.algorithm_combo.currentIndexChanged.connect(self.select_algorithm)
        self.run_all_button.clicked.connect(self.run_all)
        self.select_algorithm(0)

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

    def select_algorithm(self, index: int) -> None:
        algo = self.algorithms[index]
        self.description_label.setText(algo.description)
        self.fringe_card.set_title(f"{algo.name} fringe")
        result = run_search(algo, self.map_data.problem, min_duration=DEFAULT_MIN_DURATION)
        self.results[algo.name] = result
        self.current = result
        self.result_panel.show_pending(algo.name)
        self.load_trace(result.trace)

    def run_all(self) -> None:
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            self.comparison_results = run_comparison(
                self.algorithms, self.map_data.problem, min_duration=DEFAULT_MIN_DURATION)
        finally:
            QApplication.restoreOverrideCursor()
        self._show_comparison()

    def _show_comparison(self) -> None:
        # Filled in one go only after every run has finished, as the assignment asks.
        self.comparison_hint.hide()
        self.comparison_table.show_results(self.comparison_results)

    def load_trace(self, trace: Trace) -> None:
        self.player.load(trace)

    def _on_step(self, index: int, step: SearchStep) -> None:
        self.map_view.show_step(step)
        self.fringe_panel.show_step(step)
        if self.current is not None:
            if index == self.player.length - 1:
                self.result_panel.show_result(self.current)
            else:
                self.result_panel.show_pending(self.current.algorithm)
