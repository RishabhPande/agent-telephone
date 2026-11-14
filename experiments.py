"""Run the Agent Telephone Problem study and write results and figures.

Usage:  python3 experiments.py

Writes:
    results/results.json                 every number the article reports
    results/fig1_reliability_curves.png  reliability vs chain length
    results/fig2_verifier_placement.png  verifier placement and cost
    results/fig3_redundancy.png          redundancy, independent vs correlated

All simulations use fixed seeds and the standard library only (via
agent_telephone.py). Matplotlib is used only to draw the figures.
Re-running this script reproduces results.json exactly.
"""

import json
import os

import agent_telephone as at

BASE_SEED = 20261114
N = 20000  # runs per cell
RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "results")


def experiment_1():
    """Reliability vs chain length for several per-hop error rates."""
    p_values = [0.01, 0.02, 0.05, 0.10]
    lengths = list(range(1, 31))
    cells = {}
    for pi, p in enumerate(p_values):
        for length in lengths:
            seed = BASE_SEED + 1000 * pi + length
            est = at.chain_reliability(length, p, N, seed)
            cells[f"p={p:.2f},L={length}"] = {
                "p": p,
                "length": length,
                "reliability": est["reliability"],
                "analytic": at.exact_chain_reliability(length, p),
                "n": est["n"],
            }
    return {"p_values": p_values, "lengths": lengths, "cells": cells}


def experiment_2():
    """Verifier placement at p = 0.05, chain length 20."""
    p, length = 0.05, 20
    placements = {
        "none": frozenset(),
        "end": at.positions_end(length),
        "middle": at.positions_middle(length),
        "every_5": at.positions_every(length, 5),
        "every_hop": at.positions_every_hop(length),
    }
    q_values = [0.8, 0.95]
    cells = {}
    seed = BASE_SEED + 200000
    for name, positions in placements.items():
        for q in q_values:
            if name == "none" and q != q_values[0]:
                continue  # no verifier: q is meaningless, run once
            seed += 1
            est = at.chain_reliability(length, p, N, seed,
                                       verifier_positions=positions, q=q)
            cells[f"{name},q={q}"] = {
                "placement": name,
                "positions": sorted(positions),
                "q": q if name != "none" else 0.0,
                "reliability": est["reliability"],
                "mean_checks": est["mean_checks"],
                "n": est["n"],
            }
    cheapest = {}
    for q in q_values:
        options = [c for c in cells.values()
                   if c["placement"] != "none" and c["q"] == q
                   and c["reliability"] > 0.90]
        options.sort(key=lambda c: c["mean_checks"])
        if options:
            best = options[0]
            cheapest[f"q={q}"] = {
                "placement": best["placement"],
                "reliability": best["reliability"],
                "mean_checks": best["mean_checks"],
            }
    return {"p": p, "length": length, "q_values": q_values,
            "cells": cells, "cheapest_above_0.90": cheapest}


def experiment_3():
    """Majority-vote redundancy, independent vs correlated errors."""
    p, length = 0.05, 20
    m_values = [1, 3, 5]
    c_values = [0.0, 0.02]
    cells = {}
    seed = BASE_SEED + 400000
    for m in m_values:
        for c in c_values:
            seed += 1
            rel = at.ensemble_reliability(length, p, m, N, seed, c=c)
            cells[f"m={m},c={c}"] = {
                "m": m, "c": c, "reliability": rel, "n": N,
            }
    return {"p": p, "length": length, "m_values": m_values,
            "c_values": c_values, "cells": cells}


def make_figures(results):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    e1 = results["experiment_1"]
    plt.figure(figsize=(8, 5))
    for p in e1["p_values"]:
        ys = [e1["cells"][f"p={p:.2f},L={L}"]["reliability"]
              for L in e1["lengths"]]
        plt.plot(e1["lengths"], ys, marker="o", markersize=3,
                 label=f"p = {p:.2f} per hop")
    plt.axhline(0.5, color="gray", linestyle="--", linewidth=1)
    plt.annotate("coin flip (0.50)", xy=(1, 0.515), color="gray")
    plt.xlabel("Chain length (number of agents the result passes through)")
    plt.ylabel("Probability the final result is still correct")
    plt.title("Reliability collapses as delegation chains grow")
    plt.ylim(0, 1.02)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "fig1_reliability_curves.png"),
                dpi=200)
    plt.close()

    e2 = results["experiment_2"]
    order = ["none", "end", "middle", "every_5", "every_hop"]
    labels = ["none", "end only", "middle only", "every 5 hops", "every hop"]
    x = range(len(order))
    width = 0.38
    plt.figure(figsize=(8, 5))
    for i, q in enumerate(e2["q_values"]):
        ys = []
        for name in order:
            key = f"{name},q={q}"
            if key not in e2["cells"]:
                key = f"{name},q={e2['q_values'][0]}"
            ys.append(e2["cells"][key]["reliability"])
        offset = [v + (i - 0.5) * width for v in x]
        plt.bar(offset, ys, width=width, label=f"verifier catch rate q = {q}")
    plt.axhline(0.90, color="red", linestyle="--", linewidth=1)
    plt.annotate("0.90 target", xy=(0, 0.915), color="red")
    plt.xticks(list(x), labels)
    plt.xlabel("Verifier placement (checks per run: 0, 1, 1, 4, 20)")
    plt.ylabel("Reliability at chain length 20, p = 0.05")
    plt.title("Where you put the checker matters more than how many you add")
    plt.ylim(0, 1.05)
    plt.grid(axis="y", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "fig2_verifier_placement.png"),
                dpi=200)
    plt.close()

    e3 = results["experiment_3"]
    x = range(len(e3["m_values"]))
    width = 0.38
    plt.figure(figsize=(8, 5))
    for i, c in enumerate(e3["c_values"]):
        ys = [e3["cells"][f"m={m},c={c}"]["reliability"]
              for m in e3["m_values"]]
        offset = [v + (i - 0.5) * width for v in x]
        label = "independent errors" if c == 0.0 else f"correlated, c = {c}"
        plt.bar(offset, ys, width=width, label=label)
    plt.axhline(0.5, color="gray", linestyle="--", linewidth=1)
    plt.xticks(list(x), [f"{m} chain(s)" for m in e3["m_values"]])
    plt.xlabel("Parallel chains with majority vote (chain length 20, p = 0.05)")
    plt.ylabel("Reliability of the majority vote")
    plt.title("Redundancy amplifies: it helps winners and hurts losers")
    plt.ylim(0, 0.6)
    plt.grid(axis="y", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "fig3_redundancy.png"), dpi=200)
    plt.close()


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    results = {
        "parameters": {"base_seed": BASE_SEED, "runs_per_cell": N},
        "experiment_1": experiment_1(),
        "experiment_2": experiment_2(),
        "experiment_3": experiment_3(),
    }
    with open(os.path.join(RESULTS_DIR, "results.json"), "w") as fh:
        json.dump(results, fh, indent=2, sort_keys=True)
    make_figures(results)

    e1 = results["experiment_1"]["cells"]
    e2 = results["experiment_2"]
    e3 = results["experiment_3"]["cells"]
    print("E1  p=0.05 reliability:  L=14 ->",
          round(e1["p=0.05,L=14"]["reliability"], 4),
          " L=20 ->", round(e1["p=0.05,L=20"]["reliability"], 4))
    print("E2  cheapest placement above 0.90:", e2["cheapest_above_0.90"])
    print("E3  m=1/3/5 independent:",
          [round(e3[f"m={m},c=0.0"]["reliability"], 4) for m in (1, 3, 5)],
          " correlated c=0.02:",
          [round(e3[f"m={m},c=0.02"]["reliability"], 4) for m in (1, 3, 5)])
    print("Wrote results/results.json and 3 figures.")


if __name__ == "__main__":
    main()
