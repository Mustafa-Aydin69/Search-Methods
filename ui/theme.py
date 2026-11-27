"""Colors, fonts and the Qt stylesheet, taken from the landing page design."""

from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtGui import QFontDatabase

PAPER = "#EEF0E8"
PAPER_DEEP = "#E1E5D9"
CARD = "#F7F8F3"
INK = "#16233A"
INK_SOFT = "#55627A"
ROUTE = "#E0A100"      # selected node and final path
FRONTIER = "#3E7CB1"   # nodes waiting on the fringe
EXAMINED = "#2E8B6E"   # successors examined in the current step
MUTED = "#A9B3A4"
DANGER = "#B5452F"

# Bahnschrift is a DIN road-sign typeface bundled with Windows 10/11,
# which fits the road-map theme without shipping extra font files.
DISPLAY_FONT = "Bahnschrift"
BODY_FONT = "Segoe UI"
MONO_FONT = "Consolas"

_FONT_FILES = ("bahnschrift.ttf", "segoeui.ttf", "segoeuib.ttf", "consola.ttf", "consolab.ttf")


def load_fonts() -> None:
    """Registers the Windows font files explicitly.

    Normally Qt finds them on its own; this keeps rendering identical when Qt
    runs without the system font database (e.g. offscreen screenshots)."""
    if DISPLAY_FONT in QFontDatabase.families():
        return
    font_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    for name in _FONT_FILES:
        path = font_dir / name
        if path.exists():
            QFontDatabase.addApplicationFont(str(path))


STYLESHEET = f"""
QWidget {{
    background: {PAPER};
    color: {INK};
    font-family: "{BODY_FONT}";
    font-size: 13px;
}}
QFrame#card {{
    background: {CARD};
    border: 1px solid {PAPER_DEEP};
    border-radius: 10px;
}}
QFrame#card QLabel, QFrame#card QSlider {{ background: transparent; }}
QLabel#appTitle {{
    font-family: "{DISPLAY_FONT}";
    font-size: 26px;
    font-weight: 700;
}}
QLabel#cardTitle {{
    font-family: "{MONO_FONT}";
    font-size: 11px;
    font-weight: 700;
    color: {FRONTIER};
    letter-spacing: 1px;
}}
QLabel#heroTitle {{
    font-family: "{DISPLAY_FONT}";
    font-size: 72px;
    font-weight: 700;
    line-height: 90%;
}}
QLabel#lede {{ font-size: 17px; color: {INK_SOFT}; }}
QLabel#muted {{ color: {INK_SOFT}; }}
QLabel#mono {{ font-family: "{MONO_FONT}"; }}
QPushButton {{
    font-weight: 600;
    padding: 9px 16px;
    border-radius: 6px;
    border: 2px solid {INK};
    background: transparent;
    color: {INK};
}}
QPushButton:hover {{ background: {INK}; color: {PAPER}; }}
QPushButton:disabled {{ border-color: {MUTED}; color: {MUTED}; }}
QPushButton#primary {{ background: {INK}; color: {PAPER}; }}
QPushButton#primary:hover {{ background: {ROUTE}; border-color: {ROUTE}; color: {INK}; }}
QPushButton:focus {{ outline: none; border-color: {ROUTE}; }}
QComboBox {{
    font-weight: 600;
    padding: 7px 12px;
    border: 2px solid {INK};
    border-radius: 6px;
    background: {CARD};
    min-width: 230px;
}}
QComboBox QAbstractItemView {{
    background: {CARD};
    selection-background-color: {ROUTE};
    selection-color: {INK};
}}
QSlider::groove:horizontal {{ height: 4px; background: {PAPER_DEEP}; border-radius: 2px; }}
QSlider::handle:horizontal {{
    width: 14px; margin: -6px 0; border-radius: 7px; background: {INK};
}}
QSlider::sub-page:horizontal {{ background: {ROUTE}; border-radius: 2px; }}
QScrollArea {{ border: none; }}
"""
