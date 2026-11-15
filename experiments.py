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
    # Figure drawing lives in figures.py so the house style has one home.
    from figures import make_figures as _make_figures
    _make_figures(results)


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
