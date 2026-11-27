"""Buttons, step counter and speed slider that drive a TracePlayer."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSlider, QVBoxLayout, QWidget

from core.trace import SearchStep
from ui.trace_player import TracePlayer


class PlayerControls(QWidget):
    def __init__(self, player: TracePlayer, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._player = player

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.message = QLabel("Bir algoritma seç.")
        self.message.setWordWrap(True)
        self.message.setMinimumHeight(40)
        layout.addWidget(self.message)

        row = QHBoxLayout()
        row.setSpacing(6)
        self.first_button = self._button("«", "İlk adım", player.first)
        self.prev_button = self._button("‹", "Önceki adım", player.previous)
        self.play_button = QPushButton("Otomatik oynat")
        self.play_button.setObjectName("primary")
        self.play_button.clicked.connect(player.toggle)
        self.next_button = self._button("›", "Sonraki adım", player.next)
        self.last_button = self._button("»", "Son adım", player.last)
        for w in (self.first_button, self.prev_button, self.play_button, self.next_button, self.last_button):
            row.addWidget(w)

        self.counter = QLabel("Adım 0 / 0")
        self.counter.setObjectName("mono")
        row.addSpacing(10)
        row.addWidget(self.counter)
        row.addStretch(1)

        speed_label = QLabel("Adım arası")
        speed_label.setObjectName("muted")
        self.speed = QSlider(Qt.Orientation.Horizontal)
        self.speed.setRange(1, 20)      # tenths of a second
        self.speed.setValue(7)
        self.speed.setFixedWidth(130)
        self.speed_value = QLabel()
        self.speed_value.setObjectName("mono")
        self.speed.valueChanged.connect(self._on_speed)
        self._on_speed(self.speed.value())
        row.addWidget(speed_label)
        row.addWidget(self.speed)
        row.addWidget(self.speed_value)
        layout.addLayout(row)

        player.step_changed.connect(self._on_step)
        player.playing_changed.connect(
            lambda playing: self.play_button.setText("Duraklat" if playing else "Otomatik oynat"))

    def _button(self, text: str, tooltip: str, slot) -> QPushButton:
        b = QPushButton(text)
        b.setToolTip(tooltip)
        b.setAccessibleName(tooltip)
        b.setFixedWidth(44)
        b.clicked.connect(slot)
        return b

    def _on_speed(self, tenths: int) -> None:
        seconds = tenths / 10
        self._player.set_delay(seconds)
        self.speed_value.setText(f"{seconds:.1f} s")

    def _on_step(self, index: int, step: SearchStep) -> None:
        total = self._player.length
        self.counter.setText(f"Adım {index + 1} / {total}")
        self.message.setText(step.message)
        self.first_button.setEnabled(index > 0)
        self.prev_button.setEnabled(index > 0)
        self.next_button.setEnabled(index < total - 1)
        self.last_button.setEnabled(index < total - 1)
