"""Shared chart style for the example projects: one font, one accent colour."""
import glob
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

INK = "#16161A"
MUTED = "#5B5B63"
GRID = "#E4E2DA"
ACCENT = "#047857"
ACCENT_LIGHT = "#9FD6BF"
WARN = "#C2410C"

for path in glob.glob(os.path.expanduser("~/.fonts/IBMPlexSans-*.ttf")):
    font_manager.fontManager.addfont(path)

plt.rcParams.update({
    "font.family": "IBM Plex Sans",
    "font.size": 13,
    "text.color": INK,
    "axes.labelcolor": MUTED,
    "axes.edgecolor": GRID,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.grid": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 100,
})


def title(fig, text, sub=None):
    """Left-aligned title and optional subtitle at the top of the figure."""
    fig.text(0.05, 0.94, text, fontsize=24, fontweight="semibold", color=INK, va="top")
    if sub:
        fig.text(0.05, 0.875, sub, fontsize=15, color=MUTED, va="top")


def source(fig, text):
    fig.text(0.05, 0.03, text, fontsize=11, color=MUTED, va="bottom")
