"""Shows every fringe view of the current step, in the algorithm's own order.

The panel is generic: UCS/A* send one priority queue, IDS a stack with its depth
limit, BDS two fringes, SMA* a bounded queue, RBFS a stack plus alternatives.
"""

from __future__ import annotations

import html
import math

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QScrollArea, QVBoxLayout, QWidget

from core.trace import FringeView, SearchStep
from ui import theme


def format_value(value: float) -> str:
    return "∞" if math.isinf(value) else f"{value:g}"


def _view_html(view: FringeView) -> str:
    head = (f"<div style='font-weight:600; margin-bottom:4px'>{html.escape(view.title)}"
            f" <span style='color:{theme.INK_SOFT}; font-weight:400'>· sıralama: {html.escape(view.order_by)}"
            f" · {len(view.entries)} düğüm</span></div>")
    if not view.entries:
        return head + f"<div style='color:{theme.INK_SOFT}'>(boş)</div>"

    rows = []
    for i, entry in enumerate(view.entries):
        # The first entry is the one the algorithm will take next.
        style = f"background:{theme.FRONTIER}; color:white;" if i == 0 else ""
        values = "  ".join(
            f"{k}=<b>{format_value(v)}</b>" if k == view.order_by else f"{k}={format_value(v)}"
            for k, v in entry.values.items()
        )
        rows.append(
            f"<tr style='{style}'><td style='padding:3px 6px'>{i + 1}</td>"
            f"<td style='padding:3px 6px; font-weight:600'>{html.escape(entry.node)}</td>"
            f"<td style='padding:3px 6px'>{values}</td></tr>"
        )
    return head + f"<table cellspacing='0' style='font-family:{theme.MONO_FONT}'>{''.join(rows)}</table>"


class FringePanel(QScrollArea):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }")
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        self._layout = QVBoxLayout(content)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(14)

        self.info = QLabel()
        self.info.setTextFormat(Qt.TextFormat.RichText)
        self.views = QLabel("Henüz adım yok.")
        self.views.setTextFormat(Qt.TextFormat.RichText)
        self.views.setWordWrap(True)
        self.views.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.closed = QLabel()
        self.closed.setWordWrap(True)
        self.closed.setObjectName("muted")

        for w in (self.info, self.views, self.closed):
            self._layout.addWidget(w)
        self._layout.addStretch(1)
        self.setWidget(content)

    def show_step(self, step: SearchStep) -> None:
        self.info.setVisible(bool(step.info))
        self.info.setText(" &nbsp;·&nbsp; ".join(
            f"<span style='color:{theme.INK_SOFT}'>{html.escape(k)}:</span> <b>{html.escape(v)}</b>"
            for k, v in step.info.items()
        ))
        self.views.setText(
            "<br>".join(_view_html(v) for v in step.fringes)
            or f"<span style='color:{theme.INK_SOFT}'>Bu adımda fringe yok.</span>"
        )
        self.closed.setVisible(bool(step.closed))
        self.closed.setText("Genişletilen (closed): " + ", ".join(step.closed))
