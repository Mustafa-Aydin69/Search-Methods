"""Shows the found path, its total cost and the measured run time once a run ends."""

from __future__ import annotations

from PySide6.QtWidgets import QGridLayout, QLabel, QWidget

from core.search import SearchResult
from ui import theme


def format_seconds(seconds: float) -> str:
    return f"{seconds:.6f}"


def format_path(path: tuple[str, ...]) -> str:
    return " → ".join(path)


class ResultPanel(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(6)

        self.status = QLabel()
        self.path = QLabel()
        self.path.setWordWrap(True)
        self.cost = QLabel()
        self.time = QLabel()
        for value in (self.cost, self.time):
            value.setObjectName("mono")

        for row, (caption, value) in enumerate((
            ("Durum", self.status), ("Bulunan yol", self.path),
            ("Toplam yol maliyeti", self.cost), ("Çalışma süresi", self.time),
        )):
            label = QLabel(caption)
            label.setObjectName("muted")
            grid.addWidget(label, row, 0)
            grid.addWidget(value, row, 1)
        grid.setColumnStretch(1, 1)
        self.clear()

    def clear(self) -> None:
        self._set_status("Bir algoritma seç.", theme.INK_SOFT)
        for value in (self.path, self.cost, self.time):
            value.setText("–")

    def show_pending(self, algorithm: str) -> None:
        """While the replay runs, the result stays hidden: it belongs to the end of the search."""
        self._set_status(f"{algorithm} adım adım izleniyor…", theme.FRONTIER)
        for value in (self.path, self.cost, self.time):
            value.setText("Arama bitince gösterilecek")

    def show_result(self, result: SearchResult) -> None:
        self.time.setText(f"{format_seconds(result.elapsed_seconds)} s "
                          f"({result.timing_runs} çalıştırmaya göre)")
        if result.found:
            self._set_status(f"{result.algorithm}: çözüm bulundu", theme.EXAMINED)
            self.path.setText(format_path(result.path))
            self.cost.setText(f"{result.cost:g}")
        else:
            self._set_status(f"{result.algorithm}: Çözüm yok — başlangıçtan hedefe giden yol bulunamadı",
                             theme.DANGER)
            self.path.setText("Yol yok")
            self.cost.setText("–")

    def _set_status(self, text: str, color: str) -> None:
        self.status.setText(text)
        self.status.setStyleSheet(f"color: {color}; font-weight: 600;")
