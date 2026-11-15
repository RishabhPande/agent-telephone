"""Run the Agent Telephone Problem study and write results and figures.

Usage:  python3 experiments.py
        python3 validate.py   (checks every Monte Carlo estimate in
                               results.json against its exact value)

Writes:
    results/results.json                 every number the article reports
    results/fig1_reliability_curves.png  reliability vs chain length
    results/fig2_verifier_placement.png  verifier placement and cost
    results/fig3_redundancy.png          redundancy, independent vs correlated

Experiments 1 to 3 are the original v1.0.0 study. Experiment 4
(heterogeneous per-hop error rates) and Experiment 5 (sensitivity:
imperfect repair, false-positive checks, unequal checking costs) were
added in v1.1.0. Every cell carries the Monte Carlo estimate, its
standard error, and the exact analytical value for the same
configuration, so the simulation reads as validation of the tractable
model rather than as the primary evidence.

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
                "se": at.binomial_se(est["reliability"], est["n"]),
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
                "analytic": at.exact_verifier_reliability(
                    length, p, positions, q),
                "se": at.binomial_se(est["reliability"], est["n"]),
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
                "m": m, "c": c, "reliability": rel,
                "analytic": at.exact_ensemble_reliability(
                    at.exact_chain_reliability(length, p), m, c),
                "se": at.binomial_se(rel, N),
                "n": N,
            }
    return {"p": p, "length": length, "m_values": m_values,
            "c_values": c_values, "cells": cells}


def experiment_4():
    """Heterogeneous per-hop error rates (added in v1.1.0).

    Three 20-hop patterns mix reliable hops (p = 0.01) and unreliable
    hops (p = 0.09), ten of each, so the mean per-hop error rate is
    0.05 exactly as in Experiments 2 and 3. The question is whether
    the placement recommendation (end check first, at q = 0.95)
    survives when the bad hops sit in different places.
    """
    length = 20
    q = 0.95
    patterns = {
        "bad_first": [0.09] * 10 + [0.01] * 10,
        "bad_last": [0.01] * 10 + [0.09] * 10,
        "alternating": [0.09, 0.01] * 10,
    }
    placements = {
        "none": frozenset(),
        "middle": at.positions_middle(length),
        "end": at.positions_end(length),
    }
    cells = {}
    seed = BASE_SEED + 600000
    for pattern, p_list in patterns.items():
        for name, positions in placements.items():
            seed += 1
            est = at.chain_reliability_general(
                p_list, N, seed, verifier_positions=positions,
                q_detect=q)
            cells[f"{pattern},{name}"] = {
                "pattern": pattern,
                "placement": name,
                "positions": sorted(positions),
                "q": q if name != "none" else 0.0,
                "reliability": est["reliability"],
                "analytic": at.exact_mixed_reliability(
                    p_list, positions, q),
                "se": at.binomial_se(est["reliability"], est["n"]),
                "mean_checks": est["mean_checks"],
                "n": est["n"],
            }
    return {"length": length, "q": q, "mean_p": 0.05,
            "patterns": {k: v for k, v in patterns.items()},
            "cells": cells}


def experiment_5():
    """Sensitivity extensions (added in v1.1.0), same base case as E2/E3.

    5a: imperfect repair. The verifier detects with probability 0.95
    but a detected error is correctly repaired only with probability
    0.90, so the effective q is 0.855.
    5b: false-positive checks. The verifier repairs as in the basic
    model (q = 0.95) but also damages a correct result with
    probability f in {0.02, 0.10} per check.
    5c: unequal checking costs (analytical only). A check after hop i
    costs i units, modeling an artifact that grows along the chain.
    """
    p, length = 0.05, 20
    placements = {
        "none": frozenset(),
        "end": at.positions_end(length),
        "middle": at.positions_middle(length),
        "every_5": at.positions_every(length, 5),
        "every_hop": at.positions_every_hop(length),
    }
    cells = {}
    seed = BASE_SEED + 800000

    q_detect, q_repair = 0.95, 0.90
    q_eff = q_detect * q_repair
    for name in ("end", "every_5", "every_hop"):
        seed += 1
        positions = placements[name]
        est = at.chain_reliability_general(
            [p] * length, N, seed, verifier_positions=positions,
            q_detect=q_detect, q_repair=q_repair)
        cells[f"imperfect_repair,{name}"] = {
            "variant": "imperfect_repair",
            "placement": name,
            "positions": sorted(positions),
            "q_detect": q_detect, "q_repair": q_repair,
            "q_effective": q_eff,
            "false_positive": 0.0,
            "reliability": est["reliability"],
            "analytic": at.exact_verifier_reliability(
                length, p, positions, q_eff),
            "se": at.binomial_se(est["reliability"], est["n"]),
            "mean_checks": est["mean_checks"],
            "n": est["n"],
        }

    q = 0.95
    for f in (0.02, 0.10):
        for name, positions in placements.items():
            seed += 1
            est = at.chain_reliability_general(
                [p] * length, N, seed, verifier_positions=positions,
                q_detect=q, false_positive=f)
            cells[f"false_positive_f={f},{name}"] = {
                "variant": "false_positive",
                "placement": name,
                "positions": sorted(positions),
                "q_detect": q, "q_repair": 1.0,
                "q_effective": q,
                "false_positive": f,
                "reliability": est["reliability"],
                "analytic": at.exact_verifier_reliability(
                    length, p, positions, q, false_positive=f),
                "se": at.binomial_se(est["reliability"], est["n"]),
                "mean_checks": est["mean_checks"],
                "n": est["n"],
            }

    baseline = at.exact_chain_reliability(length, p)
    cost_rows = {}
    for name, positions in placements.items():
        if name == "none":
            continue
        rel = at.exact_verifier_reliability(length, p, positions, 0.95)
        cost = float(sum(positions))  # check after hop i costs i units
        cost_rows[name] = {
            "placement": name,
            "positions": sorted(positions),
            "cost_units": cost,
            "analytic_reliability": rel,
            "gain_over_baseline": rel - baseline,
            "gain_per_cost_unit": (rel - baseline) / cost,
        }
    breakeven = (cost_rows["end"]["gain_over_baseline"]
                 / cost_rows["middle"]["gain_over_baseline"])
    return {"p": p, "length": length, "cells": cells,
            "unequal_costs": {
                "cost_model": "a check after hop i costs i units",
                "q": 0.95,
                "baseline_exact": baseline,
                "rows": cost_rows,
                "end_vs_middle_breakeven_cost_ratio": breakeven,
            }}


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
        "experiment_4": experiment_4(),
        "experiment_5": experiment_5(),
    }
    with open(os.path.join(RESULTS_DIR, "results.json"), "w") as fh:
        json.dump(results, fh, indent=2, sort_keys=True)
    make_figures(results)

    e1 = results["experiment_1"]["cells"]
    e2 = results["experiment_2"]
    e3 = results["experiment_3"]["cells"]
    e4 = results["experiment_4"]["cells"]
    e5 = results["experiment_5"]
    print("E1  p=0.05 reliability:  L=14 ->",
          round(e1["p=0.05,L=14"]["reliability"], 4),
          " L=20 ->", round(e1["p=0.05,L=20"]["reliability"], 4),
          " (exact:", round(e1["p=0.05,L=20"]["analytic"], 4), ")")
    print("E2  cheapest placement above 0.90:", e2["cheapest_above_0.90"])
    print("E3  m=1/3/5 independent:",
          [round(e3[f"m={m},c=0.0"]["reliability"], 4) for m in (1, 3, 5)],
          " correlated c=0.02:",
          [round(e3[f"m={m},c=0.02"]["reliability"], 4) for m in (1, 3, 5)])
    print("E4  end check by pattern:",
          {pat: round(e4[f"{pat},end"]["analytic"], 4)
           for pat in ("bad_first", "bad_last", "alternating")},
          " middle check:",
          {pat: round(e4[f"{pat},middle"]["analytic"], 4)
           for pat in ("bad_first", "bad_last", "alternating")})
    print("E5  false positives f=0.10, exact end vs every_hop:",
          round(e5["cells"]["false_positive_f=0.1,end"]["analytic"], 4),
          "vs",
          round(e5["cells"]["false_positive_f=0.1,every_hop"]["analytic"], 4))
    print("Wrote results/results.json and 3 figures.")


if __name__ == "__main__":
    main()
