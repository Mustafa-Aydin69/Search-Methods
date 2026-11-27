"""Draws the graph and colors each node by its role in the current search step."""

from __future__ import annotations

from enum import Enum

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsRectItem, QGraphicsScene,
    QGraphicsSimpleTextItem, QGraphicsView, QHBoxLayout, QLabel, QWidget,
)

from core.graph import Graph
from core.trace import SearchStep, StepKind
from ui import theme

# Stretched vertically so labels under close vertical neighbours (Lugoj-Mehadia) do not collide.
_SCALE_X = 1.7
_SCALE_Y = 2.3
_RADIUS = 13


class NodeState(Enum):
    IDLE = "Beklemede"
    CLOSED = "Genişletilmiş"
    FRONTIER = "Fringe'te"
    EXAMINED = "İncelenen ardıl"
    SELECTED = "Seçilen"
    ON_PATH = "Bulunan yol"


# fill, outline, outline width, text color
_STYLE = {
    NodeState.IDLE: (theme.CARD, theme.INK, 1.6, theme.INK),
    NodeState.CLOSED: (theme.INK, theme.INK, 1.6, theme.PAPER),
    NodeState.FRONTIER: (theme.CARD, theme.FRONTIER, 4.0, theme.INK),
    NodeState.EXAMINED: (theme.EXAMINED, theme.INK, 1.6, theme.PAPER),
    NodeState.SELECTED: (theme.ROUTE, theme.INK, 2.5, theme.INK),
    NodeState.ON_PATH: (theme.ROUTE, theme.INK, 2.5, theme.INK),
}


class _NodeItem:
    def __init__(self, scene: QGraphicsScene, name: str, x: float, y: float, h: float | None) -> None:
        r = _RADIUS
        self.circle = QGraphicsEllipseItem(x - r, y - r, 2 * r, 2 * r)
        self.circle.setZValue(2)
        scene.addItem(self.circle)

        self.label = QGraphicsSimpleTextItem(name)
        self.label.setFont(QFont(theme.BODY_FONT, 9, QFont.Weight.DemiBold))
        self.label.setBrush(QColor(theme.INK))
        width = self.label.boundingRect().width()
        self.label.setPos(x - width / 2, y + r + 2)
        self.label.setZValue(3)
        scene.addItem(self.label)

        self.h_label = None
        if h is not None:
            self.h_label = QGraphicsSimpleTextItem(f"h={h:g}")
            self.h_label.setFont(QFont(theme.MONO_FONT, 8))
            self.h_label.setBrush(QColor(theme.INK_SOFT))
            hw = self.h_label.boundingRect().width()
            self.h_label.setPos(x - hw / 2, y + r + 16)
            self.h_label.setZValue(3)
            scene.addItem(self.h_label)

        # Goal gets a red dashed ring that stays visible whatever the node's state.
        self.goal_ring = QGraphicsEllipseItem(x - r - 5, y - r - 5, 2 * r + 10, 2 * r + 10)
        pen = QPen(QColor(theme.DANGER), 2.5, Qt.PenStyle.DashLine)
        self.goal_ring.setPen(pen)
        self.goal_ring.setBrush(Qt.BrushStyle.NoBrush)
        self.goal_ring.setZValue(1)
        self.goal_ring.setVisible(False)
        scene.addItem(self.goal_ring)

        self.start_ring = QGraphicsEllipseItem(x - r - 5, y - r - 5, 2 * r + 10, 2 * r + 10)
        self.start_ring.setPen(QPen(QColor(theme.INK), 2.5))
        self.start_ring.setBrush(Qt.BrushStyle.NoBrush)
        self.start_ring.setZValue(1)
        self.start_ring.setVisible(False)
        scene.addItem(self.start_ring)

    def set_state(self, state: NodeState) -> None:
        fill, outline, width, _ = _STYLE[state]
        self.circle.setBrush(QBrush(QColor(fill)))
        self.circle.setPen(QPen(QColor(outline), width))


class _EdgeItem:
    def __init__(self, scene: QGraphicsScene, p1: tuple[float, float], p2: tuple[float, float], cost: float) -> None:
        self.line = QGraphicsLineItem(p1[0], p1[1], p2[0], p2[1])
        self.line.setZValue(0)
        scene.addItem(self.line)

        text = QGraphicsSimpleTextItem(f"{cost:g}")
        text.setFont(QFont(theme.MONO_FONT, 8))
        text.setBrush(QColor(theme.INK_SOFT))
        rect = text.boundingRect()
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        box = QGraphicsRectItem(QRectF(mx - rect.width() / 2 - 3, my - rect.height() / 2 - 1,
                                       rect.width() + 6, rect.height() + 2))
        box.setBrush(QColor(theme.CARD))
        box.setPen(QPen(QColor(theme.PAPER_DEEP), 1))
        box.setZValue(1)
        text.setPos(mx - rect.width() / 2, my - rect.height() / 2)
        text.setZValue(1.5)
        scene.addItem(box)
        scene.addItem(text)
        self.set_highlight(0)

    def set_highlight(self, level: int) -> None:
        """0 = normal, 1 = path being explored, 2 = final path."""
        color, width = {0: (theme.MUTED, 1.6), 1: (theme.ROUTE, 3.0), 2: (theme.ROUTE, 7.0)}[level]
        pen = QPen(QColor(color), width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        self.line.setPen(pen)


class MapView(QGraphicsView):
    def __init__(self, graph: Graph, start: str, goal: str,
                 heuristic: dict[str, float] | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setStyleSheet(f"background: {theme.CARD}; border: none;")

        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self._start, self._goal = start, goal

        def to_scene(name: str) -> tuple[float, float]:
            x, y = graph.position(name)
            return x * _SCALE_X, -y * _SCALE_Y  # map y grows upward, screen y downward

        self._edges: dict[frozenset[str], _EdgeItem] = {}
        for a, b, cost in graph.edges():
            self._edges[frozenset((a, b))] = _EdgeItem(self._scene, to_scene(a), to_scene(b), cost)

        self._nodes: dict[str, _NodeItem] = {}
        for name in graph.nodes:
            x, y = to_scene(name)
            self._nodes[name] = _NodeItem(self._scene, name, x, y, (heuristic or {}).get(name))
        self._nodes[start].start_ring.setVisible(True)
        self._nodes[goal].goal_ring.setVisible(True)

        self._scene.setSceneRect(self._scene.itemsBoundingRect().adjusted(-20, -20, 20, 20))
        self.reset()

    def reset(self) -> None:
        for node in self._nodes.values():
            node.set_state(NodeState.IDLE)
        for edge in self._edges.values():
            edge.set_highlight(0)

    def show_step(self, step: SearchStep) -> None:
        self.reset()
        frontier = {e.node for view in step.fringes for e in view.entries}
        final = step.kind is StepKind.GOAL

        # Later assignments win, so the list runs from weakest to strongest state.
        for name in step.closed:
            self._set(name, NodeState.CLOSED)
        for name in frontier:
            self._set(name, NodeState.FRONTIER)
        for name in step.successors:
            # Already-expanded neighbours are examined too but stay dark to avoid confusion.
            if name not in step.closed:
                self._set(name, NodeState.EXAMINED)
        if final:
            for name in step.path:
                self._set(name, NodeState.ON_PATH)
        if step.selected:
            self._set(step.selected, NodeState.ON_PATH if final else NodeState.SELECTED)

        for a, b in zip(step.path, step.path[1:]):
            edge = self._edges.get(frozenset((a, b)))
            if edge:
                edge.set_highlight(2 if final else 1)

    def _set(self, name: str, state: NodeState) -> None:
        if name in self._nodes:
            self._nodes[name].set_state(state)

    def resizeEvent(self, event) -> None:  # noqa: N802 (Qt naming)
        super().resizeEvent(event)
        self.fitInView(self._scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)


class MapLegend(QWidget):
    _ITEMS = (
        (NodeState.SELECTED, "Seçilen"),
        (NodeState.EXAMINED, "İncelenen ardıl"),
        (NodeState.FRONTIER, "Fringe'te"),
        (NodeState.CLOSED, "Genişletilmiş"),
    )

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(16)
        for state, text in self._ITEMS:
            fill, outline, width, _ = _STYLE[state]
            row.addWidget(self._swatch(f"background:{fill}; border:{max(2, int(width))}px solid {outline};", text))
        row.addWidget(self._swatch(f"background:{theme.CARD}; border:2px dashed {theme.DANGER};", "Hedef"))
        row.addWidget(self._swatch(f"background:{theme.CARD}; border:3px double {theme.INK};", "Başlangıç"))
        row.addStretch(1)

    @staticmethod
    def _swatch(style: str, text: str) -> QWidget:
        box = QWidget()
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        dot = QLabel()
        dot.setFixedSize(14, 14)
        dot.setStyleSheet(style + " border-radius: 7px;")
        label = QLabel(text)
        label.setObjectName("muted")
        lay.addWidget(dot)
        lay.addWidget(label)
        return box
