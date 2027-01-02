"""Validate every Monte Carlo estimate in results.json against its exact value.

Usage:  python3 validate.py

The model in this repository is deliberately tractable: every simulated
configuration also has an exact analytical reliability, stored in
results.json next to the Monte Carlo estimate. This script checks that
each estimate lies within 3 standard errors of its exact value, where
the standard error is the binomial standard error of the exact value,
sqrt(R (1 - R) / n). At n = 20,000 runs the largest possible standard
error (at R = 0.5) is about 0.00354, so the 3-standard-error band is at
most about 0.011 wide. A failure means the simulator and the analytics
disagree by more than sampling noise can explain, and one of them is
wrong.

Exits with status 0 when every check passes, 1 otherwise.
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results", "results.json")
TOLERANCE_SE = 3.0


def iter_cells(results):
    for exp_name in sorted(k for k in results if k.startswith("experiment_")):
        exp = results[exp_name]
        for cell_name, cell in sorted(exp.get("cells", {}).items()):
            if "reliability" in cell and "analytic" in cell:
                yield f"{exp_name}:{cell_name}", cell


def main():
    with open(RESULTS) as fh:
        results = json.load(fh)
    failures = []
    worst = (0.0, None)
    count = 0
    for name, cell in iter_cells(results):
        count += 1
        exact = cell["analytic"]
        est = cell["reliability"]
        n = cell["n"]
        se = math.sqrt(exact * (1.0 - exact) / n)
        if se > 0:
            z = abs(est - exact) / se
        else:
            # exact value of 0 or 1: there is no sampling noise to allow for
            z = 0.0 if abs(est - exact) < 1e-12 else math.inf
        if z > worst[0]:
            worst = (z, name)
        if not z <= TOLERANCE_SE:  # written this way so a NaN estimate fails
            failures.append((name, est, exact, z))
    print(f"Checked {count} Monte Carlo cells against their exact values.")
    if count == 0:
        print("FAIL: results.json has no cells to check.")
        return 1
    print(f"Largest deviation: {worst[0]:.2f} standard errors ({worst[1]}).")
    if failures:
        print(f"FAIL: {len(failures)} cell(s) beyond {TOLERANCE_SE} "
              "standard errors:")
        for name, est, exact, z in failures:
            print(f"  {name}: estimate {est:.4f}, exact {exact:.4f}, "
                  f"z = {z:.2f}")
        return 1
    print(f"PASS: every estimate is within {TOLERANCE_SE} standard errors "
          "of its exact value.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
