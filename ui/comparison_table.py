"""Side-by-side table in the assignment's layout: algorithm, path, total cost, run time."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QAbstractItemView, QHeaderView, QTableWidget, QTableWidgetItem, QWidget

from core.search import SearchResult
from ui import theme
from ui.result_panel import format_path, format_seconds

COLUMNS = ("Algoritma", "Bulunan yol", "Toplam yol maliyeti", "Çalışma süresi (s)")


class ComparisonTable(QTableWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(0, len(COLUMNS), parent)
        self.setHorizontalHeaderLabels(COLUMNS)
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.setWordWrap(True)
        self.setShowGrid(False)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # read-only: no focus box on the first cell
        header = self.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # full path, never cut
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.setStyleSheet(f"""
            QTableWidget {{ background: transparent; border: none; }}
            QHeaderView::section {{
                background: transparent; border: none; border-bottom: 2px solid {theme.INK};
                font-family: "{theme.MONO_FONT}"; font-size: 11px; font-weight: 700;
                color: {theme.INK_SOFT}; padding: 4px 8px; text-align: left;
            }}
            QTableWidget::item {{ border-bottom: 1px solid {theme.PAPER_DEEP}; padding: 4px 8px; }}
        """)

    def show_results(self, results: list[SearchResult]) -> None:
        self.setRowCount(len(results))
        for row, r in enumerate(results):
            cells = (
                r.algorithm,
                format_path(r.path) if r.found else "Çözüm yok",
                f"{r.cost:g}" if r.found else "–",
                format_seconds(r.elapsed_seconds),
            )
            for col, text in enumerate(cells):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                if col == 0:
                    font = item.font()
                    font.setBold(True)
                    item.setFont(font)
                if not r.found and col == 1:
                    item.setForeground(QColor(theme.DANGER))
                self.setItem(row, col, item)
        self.resizeRowsToContents()
