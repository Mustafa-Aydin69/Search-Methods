"""Locations of bundled data files."""

import sys
from pathlib import Path

# PyInstaller unpacks bundled files under sys._MEIPASS; in development they sit next to the code.
_BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))

ROMANIA_MAP = _BASE / "data" / "romania.json"
