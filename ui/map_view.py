"""Draws the graph and colors each node by its role in the current search step."""

from __future__ import annotations

import math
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

# Equal scales keep the map's true shape, so fitInView can fill the card evenly.
_SCALE = 1.0
_RADIUS = 10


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


# Candidate label sides as screen angles (y grows downward).
_SIDES = {"below": math.pi / 2, "right": 0.0, "left": math.pi, "above": -math.pi / 2}


def _label_side(road_angles: list[float]) -> str:
    """Side whose direction is farthest from every road leaving the node."""
    def clearance(side: float) -> float:
        return min((abs(math.remainder(side - a, math.tau)) for a in road_angles), default=math.pi)
    return max(_SIDES, key=lambda side: clearance(_SIDES[side]))


class _NodeItem:
    def __init__(self, scene: QGraphicsScene, name: str, x: float, y: float, h: float | None,
                 road_angles: list[float]) -> None:
        r = _RADIUS
        self.circle = QGraphicsEllipseItem(x - r, y - r, 2 * r, 2 * r)
        self.circle.setZValue(2)
        scene.addItem(self.circle)

        # Name with the h value under it, placed on the side free of roads so it
        # never covers a road or its cost label.
        self.label = QGraphicsSimpleTextItem(name)
        self.label.setFont(QFont(theme.BODY_FONT, 7, QFont.Weight.Bold))
        self.label.setBrush(QColor(theme.INK))
        self.h_label = QGraphicsSimpleTextItem(f"h={h:g}" if h is not None else "")
        self.h_label.setFont(QFont(theme.MONO_FONT, 6))
        self.h_label.setBrush(QColor(theme.INK_SOFT))

        nw, nh = self.label.boundingRect().width(), self.label.boundingRect().height()
        hw, hh = self.h_label.boundingRect().width(), self.h_label.boundingRect().height()
        block_w, block_h = max(nw, hw), nh + hh - 2
        side = _label_side(road_angles)
        gap = r + 6  # clears the start and goal rings too
        if side == "below":
            left, top = x - block_w / 2, y + gap
        elif side == "above":
            left, top = x - block_w / 2, y - gap - block_h
        elif side == "right":
            left, top = x + gap, y - block_h / 2
        else:
            left, top = x - gap - block_w, y - block_h / 2
        align_right = side == "left"
        self.label.setPos(left + (block_w - nw if align_right else (block_w - nw) / 2 if side in ("below", "above") else 0), top)
        self.h_label.setPos(left + (block_w - hw if align_right else (block_w - hw) / 2 if side in ("below", "above") else 0), top + nh - 2)
        for item in (self.label, self.h_label):
            item.setZValue(3)
            scene.addItem(item)

        # Goal gets a red dashed ring that stays visible whatever the node's state.
        self.goal_ring = QGraphicsEllipseItem(x - r - 4, y - r - 4, 2 * r + 8, 2 * r + 8)
        pen = QPen(QColor(theme.DANGER), 2.5, Qt.PenStyle.DashLine)
        self.goal_ring.setPen(pen)
        self.goal_ring.setBrush(Qt.BrushStyle.NoBrush)
        self.goal_ring.setZValue(1)
        self.goal_ring.setVisible(False)
        scene.addItem(self.goal_ring)

        self.start_ring = QGraphicsEllipseItem(x - r - 4, y - r - 4, 2 * r + 8, 2 * r + 8)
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
        text.setFont(QFont(theme.MONO_FONT, 6))
        text.setBrush(QColor(theme.INK_SOFT))
        rect = text.boundingRect()
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        # Nudge the label off the line, perpendicular to it, so the road stays visible.
        length = math.hypot(p2[0] - p1[0], p2[1] - p1[1]) or 1.0
        nx, ny = -(p2[1] - p1[1]) / length, (p2[0] - p1[0]) / length
        if ny > 0 or (ny == 0 and nx < 0):
            nx, ny = -nx, -ny  # always to the upper/right side
        mx, my = mx + nx * 7, my + ny * 7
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
        color, width = {0: (theme.MUTED, 1.2), 1: (theme.ROUTE, 2.5), 2: (theme.ROUTE, 5.0)}[level]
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
            return x * _SCALE, -y * _SCALE  # map y grows upward, screen y downward

        self._edges: dict[frozenset[str], _EdgeItem] = {}
        for a, b, cost in graph.edges():
            self._edges[frozenset((a, b))] = _EdgeItem(self._scene, to_scene(a), to_scene(b), cost)

        self._nodes: dict[str, _NodeItem] = {}
        for name in graph.nodes:
            x, y = to_scene(name)
            angles = [math.atan2(to_scene(nb.name)[1] - y, to_scene(nb.name)[0] - x) for nb in graph.neighbors(name)]
            self._nodes[name] = _NodeItem(self._scene, name, x, y, (heuristic or {}).get(name), angles)
        self._nodes[start].start_ring.setVisible(True)
        self._nodes[goal].goal_ring.setVisible(True)

        self._scene.setSceneRect(self._scene.itemsBoundingRect().adjusted(-8, -8, 8, 8))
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
