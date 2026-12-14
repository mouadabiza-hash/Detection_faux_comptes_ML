"""Figures du rapport et de la présentation.

Les autres figures sont produites par make_figures_full.py.
Lancer depuis la racine du projet :  .venv\\Scripts\\python report\\make_figures.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import os
SLIDES = os.environ.get("SLIDES") == "1"          # SLIDES=1 : version sans-serif pour la présentation
OUT = Path(__file__).parent / "figures" / ("slides" if SLIDES else "")
OUT.mkdir(parents=True, exist_ok=True)

INK, GREY, LIGHT = "#1d2433", "#8a91a0", "#e6e8ec"
HUMAN, SOCIAL, TRAD = "#2b5c8a", "#b3263a", "#c47f17"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Cambria", "DejaVu Serif"], "mathtext.fontset": "cm",
    "font.size": 9, "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .6,
    "xtick.major.width": .6, "ytick.major.width": .6, "legend.frameon": False,
    "savefig.bbox": "tight", "savefig.pad_inches": .02,
})
if SLIDES:
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"], "mathtext.fontset": "dejavusans"})


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png", dpi=220)
    plt.close(fig)


def label_bars(ax, bars, fmt, dx=.6):
    for b in bars:
        w = b.get_width()
        ax.text(w + dx, b.get_y() + b.get_height() / 2, fmt(w), va="center", fontsize=8, color=INK)


# 10. Pipeline ---------------------------------------------------------------------------------
steps = ["8 groupes\nusers.csv", "nettoyage\n3 formats\nde date", "suppression\ndes fuites\n(26 colonnes)", "21 features\nprofil",
         "CV 5 folds\n4 modèles", "test unique\n+ généra-\nlisation", "SHAP\n+ démo"]
fig, ax = plt.subplots(figsize=(7.2, .95))
for i, s in enumerate(steps):
    ax.add_patch(matplotlib.patches.FancyBboxPatch((i * 1.0 + .05, .1), .82, .8, boxstyle="round,pad=0,rounding_size=.06",
                                                   fc="white" if i not in (2, 5) else "#f6e3e6", ec=INK, lw=.7))
    ax.text(i * 1.0 + .46, .5, s, ha="center", va="center", fontsize=6.3, color=INK, linespacing=1.25)
    if i < len(steps) - 1:
        ax.annotate("", (i + 1.05, .5), (i + .87, .5), arrowprops=dict(arrowstyle="-|>", lw=.7, color=INK))
ax.set_xlim(0, len(steps)); ax.set_ylim(0, 1); ax.axis("off")
save(fig, "pipeline")
print("figures:", sorted(p.name for p in OUT.glob("*.pdf")))
