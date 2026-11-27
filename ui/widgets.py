"""Small building blocks shared by the screens."""

from __future__ import annotations

from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget


class Card(QFrame):
    """Rounded panel with an uppercase title, matching the landing page cards."""

    def __init__(self, title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(16, 12, 16, 14)
        self.body.setSpacing(8)
        self.title_label = QLabel(title.upper())
        self.title_label.setObjectName("cardTitle")
        self.body.addWidget(self.title_label)

    def set_title(self, title: str) -> None:
        self.title_label.setText(title.upper())
