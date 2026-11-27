"""Separate window for the comparison table, so the map keeps the main screen's space."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QWidget

from core.search import SearchResult
from ui.comparison_table import ComparisonTable
from ui.widgets import Card


class ComparisonDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Toplu karşılaştırma")
        self.setMinimumWidth(980)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        card = Card("Toplu karşılaştırma (BDS hariç)")
        note = QLabel("Aynı başlangıç, hedef ve maliyetlerle çalıştırıldı. "
                      "Süreler animasyon olmadan, tekrarlı ölçümle alındı.")
        note.setObjectName("muted")
        note.setWordWrap(True)
        self.table = ComparisonTable()
        # Every row must be visible at once, so the table never scrolls vertically.
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        card.body.addWidget(note)
        card.body.addWidget(self.table, 1)
        layout.addWidget(card, 1)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        close = QPushButton("Kapat")
        close.clicked.connect(self.accept)
        buttons.addWidget(close)
        layout.addLayout(buttons)

    def show_results(self, results: list[SearchResult]) -> None:
        self.table.show_results(results)
        rows = sum(self.table.rowHeight(r) for r in range(self.table.rowCount()))
        self.table.setMinimumHeight(self.table.horizontalHeader().height() + rows + 6)
        self.resize(max(self.width(), 980), self.sizeHint().height())
        self.show()
        self.raise_()
        self.activateWindow()
