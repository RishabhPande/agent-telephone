"""Regenerate all figures (and the README hero banner) in one house style.

Usage:  python3 figures.py

Reads results/results.json (never writes it) and redraws:
    results/fig1_reliability_curves.png
    results/fig2_verifier_placement.png
    results/fig3_redundancy.png
    docs/hero.png

Style: white background, ink-navy text (#1B2A4A), one accent family
(blue for data, orange for the headline series, teal for the checker),
light dashed gridlines on the value axis only, no top/right spines,
headline values annotated directly on every plot.

Since v1.1.0 the figures follow the article's exact-first convention:
lines and quoted callout values are the exact analytical values, bars
and markers are the Monte Carlo estimates with 95 percent intervals
where shown, and every figure carries a footnote stating that this is
a stylized model, not a measurement of deployed agents.
"""

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(HERE, "results")
DOCS_DIR = os.path.join(HERE, "docs")

INK = "#1B2A4A"
MUTED = "#5A6B8A"
GRID = "#D9DEE7"
BLUE = "#2E5EAA"
LIGHT_BLUE = "#8FB4DE"
ORANGE = "#E67E22"
RED = "#C0392B"
TEAL = "#0E9594"
PALE = "#F4F6FA"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "axes.edgecolor": GRID,
    "axes.labelcolor": INK,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "axes.labelsize": 11,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "legend.frameon": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
})


def _clean(ax, ygrid=True):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    if ygrid:
        ax.grid(axis="y", color=GRID, linestyle="--", linewidth=0.8,
                alpha=0.8)
    ax.set_axisbelow(True)


def _footnote(fig, text):
    fig.text(0.5, 0.012, text, ha="center", fontsize=8.5, color=MUTED,
             style="italic")


def fig1(results):
    e1 = results["experiment_1"]
    colors = {0.01: "#7FB3D5", 0.02: BLUE, 0.05: ORANGE, 0.10: RED}
    fig, ax = plt.subplots(figsize=(8, 5))
    for p in e1["p_values"]:
        exact = [e1["cells"][f"p={p:.2f},L={L}"]["analytic"]
                 for L in e1["lengths"]]
        mc = [e1["cells"][f"p={p:.2f},L={L}"]["reliability"]
              for L in e1["lengths"]]
        lw = 2.8 if p == 0.05 else 1.8
        ax.plot(e1["lengths"], exact, color=colors[p], linewidth=lw,
                label=f"p = {p:.2f} per hop", zorder=3)
        ax.plot(e1["lengths"], mc, color=colors[p], linewidth=0,
                marker="o", markersize=3.5 if p == 0.05 else 3,
                alpha=0.55, zorder=4)
    ax.axhline(0.5, color=MUTED, linestyle="--", linewidth=1.1, zorder=1)
    ax.annotate("coin flip (0.50)", xy=(21.5, 0.515), color=MUTED,
                fontsize=10)
    y14 = e1["cells"]["p=0.05,L=14"]["analytic"]
    ax.scatter([14], [y14], s=130, facecolor="white", edgecolor=ORANGE,
               linewidth=2.2, zorder=5)
    ax.annotate(f"14 agents at p = 0.05: {y14:.3f} (exact)\n"
                "reliability is a coin flip",
                xy=(14, y14), xytext=(15.5, 0.68),
                fontsize=10.5, color=INK, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=ORANGE, linewidth=1.4,
                                connectionstyle="arc3,rad=-0.2"))
    ax.set_xlabel("Chain length (agents the result passes through)")
    ax.set_ylabel("Probability the final result is still correct")
    ax.set_title("Reliability collapses as delegation chains grow")
    ax.set_ylim(0, 1.04)
    ax.set_xlim(1, 30)
    _clean(ax)
    ax.legend(loc="lower left")
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    _footnote(fig, "Lines: exact values, (1 - p)^L. Markers: Monte Carlo "
                   "estimates, 20,000 runs per point.\n"
                   "A stylized model, not a measurement of deployed agents.")
    fig.savefig(os.path.join(RESULTS_DIR, "fig1_reliability_curves.png"),
                dpi=200)
    plt.close(fig)


def fig2(results):
    e2 = results["experiment_2"]
    order = ["none", "end", "middle", "every_5", "every_hop"]
    labels = ["none", "end only", "middle only", "every 5 hops", "every hop"]
    x = np.arange(len(order))
    width = 0.38
    fig, ax = plt.subplots(figsize=(8, 5))
    # The "none" condition gets a single bar: with no verifier, the
    # catch rate q is meaningless, so there is nothing to pair.
    none = e2["cells"]["none,q=0.8"]
    bar = ax.bar([x[0]], [none["reliability"]], width=0.55,
                 color="#9AA7BD", label="no verifier", zorder=3)
    ax.errorbar([x[0]], [none["reliability"]],
                yerr=[1.96 * none["se"]], color=INK, capsize=3,
                linewidth=1.0, zorder=4)
    ax.annotate(f"{none['reliability']:.3f}",
                xy=(x[0], none["reliability"] + 0.018),
                ha="center", fontsize=9, color=INK)
    series = [(0.8, LIGHT_BLUE, "catch rate q = 0.80"),
              (0.95, BLUE, "catch rate q = 0.95")]
    for i, (q, color, label) in enumerate(series):
        xs = x[1:] + (i - 0.5) * width
        ys = [e2["cells"][f"{name},q={q}"]["reliability"] for name in order[1:]]
        ses = [e2["cells"][f"{name},q={q}"]["se"] for name in order[1:]]
        bars = ax.bar(xs, ys, width=width, color=color,
                      label=label, zorder=3)
        ax.errorbar(xs, ys, yerr=[1.96 * s for s in ses], color=INK,
                    capsize=3, linewidth=1.0, zorder=4, linestyle="none")
        for bx, y in zip(xs, ys):
            ax.annotate(f"{y:.3f}", xy=(bx, y + 0.018),
                        ha="center", fontsize=9, color=INK)
    ax.axhline(0.90, color=RED, linestyle="--", linewidth=1.1, zorder=1)
    ax.annotate("0.90 target", xy=(-0.48, 0.915), color=RED, fontsize=10,
                ha="left")
    end95 = e2["cells"]["end,q=0.95"]["analytic"]
    mid95 = e2["cells"]["middle,q=0.95"]["analytic"]
    end95_mc = e2["cells"]["end,q=0.95"]["reliability"]
    mid95_mc = e2["cells"]["middle,q=0.95"]["reliability"]
    ax.annotate(f"end check: {end95:.3f} (exact)", xy=(1 + width / 2, end95_mc),
                xytext=(2.05, 1.065), fontsize=10.5, color=INK,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, linewidth=1.2))
    ax.annotate(f"middle check: {mid95:.3f} (exact)",
                xy=(2 + width / 2, mid95_mc),
                xytext=(2.85, 0.68), fontsize=10.5, color=INK,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK, linewidth=1.2))
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel("Verifier placement (checks per run: 0, 1, 1, 4, 20)")
    ax.set_ylabel("Reliability at chain length 20, p = 0.05")
    ax.set_title("Where you put the checker matters more\n"
                 "than how many you add", pad=30)
    ax.set_ylim(0, 1.12)
    _clean(ax)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    _footnote(fig, "Bars: Monte Carlo estimates with 95 percent intervals, "
                   "20,000 runs per bar. Callouts: exact values.\n"
                   "A stylized model, not a measurement of deployed agents.")
    fig.savefig(os.path.join(RESULTS_DIR, "fig2_verifier_placement.png"),
                dpi=200)
    plt.close(fig)


def fig3(results):
    e3 = results["experiment_3"]
    x = np.arange(len(e3["m_values"]))
    width = 0.38
    fig, ax = plt.subplots(figsize=(8, 5))
    series = [(0.0, BLUE, "independent errors"),
              (0.02, ORANGE, "correlated errors, c = 0.02")]
    tops = {}
    for i, (c, color, label) in enumerate(series):
        ys = [e3["cells"][f"m={m},c={c}"]["reliability"]
              for m in e3["m_values"]]
        ses = [e3["cells"][f"m={m},c={c}"]["se"] for m in e3["m_values"]]
        bars = ax.bar(x + (i - 0.5) * width, ys, width=width, color=color,
                      label=label, zorder=3)
        ax.errorbar(x + (i - 0.5) * width, ys,
                    yerr=[1.96 * s for s in ses], color=INK, capsize=3,
                    linewidth=1.0, zorder=4, linestyle="none")
        for bar, y in zip(bars, ys):
            ax.annotate(f"{y:.3f}", xy=(bar.get_x() + bar.get_width() / 2,
                                         y + 0.012),
                        ha="center", fontsize=9.5, color=INK)
        tops[c] = ys
    ax.axhline(0.5, color=MUTED, linestyle="--", linewidth=1.1, zorder=1)
    ax.annotate("coin flip (0.50)", xy=(2.45, 0.508), color=MUTED,
                fontsize=10, ha="right")
    xs = [v - width / 2 for v in x]
    arrow = FancyArrowPatch((xs[0], tops[0.0][0] + 0.055),
                            (xs[2], tops[0.0][2] + 0.055),
                            arrowstyle="->", color=INK, linewidth=1.3,
                            linestyle="--", shrinkA=2, shrinkB=2)
    ax.add_patch(arrow)
    exact_votes = [e3["cells"][f"m={m},c=0.0"]["analytic"]
                   for m in e3["m_values"]]
    ax.annotate("majority vote pushes a weak chain down\n(exact: "
                + ", ".join(f"{v:.3f}" for v in exact_votes) + ")",
                xy=(1, 0.452), ha="center", fontsize=10.5, color=INK,
                fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{m} chain(s)" for m in e3["m_values"]])
    ax.set_xlabel("Parallel chains with majority vote "
                  "(chain length 20, p = 0.05)")
    ax.set_ylabel("Reliability of the majority vote")
    ax.set_title("Redundancy amplifies: it helps winners and hurts losers")
    ax.set_ylim(0, 0.6)
    _clean(ax)
    ax.legend(loc="upper left")
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    _footnote(fig, "Bars: Monte Carlo estimates with 95 percent intervals, "
                   "20,000 runs per configuration. Quoted values: exact.\n"
                   "A stylized model, not a measurement of deployed agents.")
    fig.savefig(os.path.join(RESULTS_DIR, "fig3_redundancy.png"), dpi=200)
    plt.close(fig)


def make_figures(results):
    fig1(results)
    fig2(results)
    fig3(results)


def make_hero():
    os.makedirs(DOCS_DIR, exist_ok=True)
    fig = plt.figure(figsize=(12.8, 6.4), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1280)
    ax.set_ylim(0, 640)
    ax.axis("off")

    # Vertical gradient background, deep ink navy to a slightly lighter base.
    grad = np.linspace(0, 1, 256).reshape(-1, 1)
    top = np.array([13, 20, 40]) / 255.0
    bottom = np.array([27, 42, 74]) / 255.0
    img = (top[None, None, :] * (1 - grad[:, :, None])
           + bottom[None, None, :] * grad[:, :, None])
    ax.imshow(img, extent=[0, 1280, 0, 640], aspect="auto", origin="lower",
              zorder=0)

    ax.text(640, 545, "The Agent Telephone Problem", ha="center",
            va="center", fontsize=43, fontweight="bold", color="white")
    ax.text(640, 462,
            "An agent that is right 95 percent of the time becomes a coin "
            "flip\nafter about 14 handoffs.",
            ha="center", va="center", fontsize=21.5, color="#C9D6EE",
            linespacing=1.45)
    ax.text(640, 372, "unless someone in the chain checks the work",
            ha="center", va="center", fontsize=19, color="#7FE3DF",
            style="italic")

    # Chain motif: nodes fade and warm as errors compound, then a bright
    # teal checker node with a check mark closes the chain.
    n_nodes = 9
    xs = np.linspace(150, 1040, n_nodes)
    y = 205
    node_colors = ["#DCE7F7", "#B9CFEF", "#93B1E0", "#6E97D4", "#4E7FC4",
                   "#D98E4A", "#E67E22", "#D96C1E"]
    for i in range(n_nodes - 1):
        ax.plot([xs[i], xs[i + 1]], [y, y], color="#5A6B8A", linewidth=3,
                zorder=1, solid_capstyle="round")
    for i, (cx, col) in enumerate(zip(xs[:-1], node_colors)):
        ax.add_patch(Circle((cx, y), 27, facecolor=col,
                            edgecolor="white", linewidth=1.6, zorder=2))
        ax.text(cx, y, str(i + 1), ha="center", va="center", fontsize=13,
                color="#10182B", fontweight="bold", zorder=3)
    cx = xs[-1]
    ax.add_patch(Circle((cx, y), 47, facecolor="none", edgecolor="#0E9594",
                        linewidth=2, alpha=0.45, zorder=1))
    ax.add_patch(Circle((cx, y), 38, facecolor="#0E9594",
                        edgecolor="white", linewidth=2.2, zorder=2))
    ax.plot([cx - 15, cx - 4, cx + 17], [y, y - 11, y + 14], color="white",
            linewidth=5.5, solid_capstyle="round", solid_joinstyle="round",
            zorder=3)
    ax.text(cx, y - 78, "the checker", ha="center", va="center",
            fontsize=15, color="#7FE3DF", fontweight="bold")
    ax.text(150, y - 78, "errors compound at every hop", ha="left",
            va="center", fontsize=14, color="#8FA3C4")

    ax.text(640, 52, "github.com/RishabhPande/agent-telephone",
            ha="center", va="center", fontsize=15.5, color="#8FA3C4")
    fig.savefig(os.path.join(DOCS_DIR, "hero.png"))
    plt.close(fig)


def main():
    with open(os.path.join(RESULTS_DIR, "results.json")) as fh:
        results = json.load(fh)
    make_figures(results)
    make_hero()
    print("Redrew 3 figures and docs/hero.png from results/results.json.")


if __name__ == "__main__":
    main()
