"""Shared visual constants and font discovery for the desktop interface."""

import tkinter as tk
from tkinter import font as tkfont


CANVAS = "#FFFFFF"
CHROME = "#F4F6F9"
BORDER = "#D5DCE6"
INK = "#1E293B"
MUTED = "#64748B"
ACCENT = "#2563EB"
ACCENT_SOFT = "#DBEAFE"
TEAL = "#0F766E"
AMBER = "#B45309"
ROSE = "#BE123C"


def select_sans_serif(root: tk.Misc) -> str:
    """Choose a crisp available sans-serif family for interface text."""
    available = set(tkfont.families(root))
    for family in ("Inter", "Noto Sans", "Liberation Sans", "DejaVu Sans",
                   "Segoe UI", "Helvetica"):
        if family in available:
            return family
    return "TkDefaultFont"


def select_monospace(root: tk.Misc) -> str:
    """Choose a readable monospace family for IDs and coordinates."""
    available = set(tkfont.families(root))
    for family in ("JetBrains Mono", "Noto Sans Mono", "Liberation Mono",
                   "DejaVu Sans Mono", "Consolas", "Courier"):
        if family in available:
            return family
    return "TkFixedFont"
