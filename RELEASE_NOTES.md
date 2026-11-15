# Release notes

## v1.1.0 (prepared, not yet released)

Scientific revision of the article and study. **Whether results
changed: no result values changed.** All v1.0.0 Monte Carlo estimates
are reproduced byte-identically from the same seeds. The revision
changes presentation and framing (exact analytical values are now the
headline numbers; Monte Carlo estimates are reported with standard
errors as validation of the formulas) and adds coverage. One
conclusion is qualified: "checking every hop is best" holds only
while checks rarely damage clean work.

- Article: Related work section and an explicit positioning
  statement; simulation-versus-real-world scope stated in the
  abstract, conclusions, and every figure caption; q defined as
  detect-and-correctly-repair against a correct reference, with a
  plausibility discussion; equal-cost-per-check assumption stated.
- Exact analytical formulas added throughout; the no-checker baseline
  (20 hops, p = 0.05) is unified as the exact 0.3585.
- Experiment 4 (new): heterogeneous per-hop error rates. The
  end-check recommendation survives and is provable for any
  arrangement; a middle check's value depends on where the bad hops
  sit (0.39 to 0.88).
- Experiment 5 (new): sensitivity to imperfect repair (hold),
  false-positive checks (at a 10 percent false-positive rate the
  every-hop ranking flips and the end check wins outright), and
  unequal checking costs (end check still most cost-efficient under
  linear cost growth; break-even vs the middle check at a cost ratio
  of about 2.7).
- `validate.py` (new): every Monte Carlo estimate checked against
  its exact value at 3 standard errors; passes on all 157
  configurations.
- Figures redrawn: exact curves plus Monte Carlo markers, 95 percent
  intervals on the bar charts, single no-verifier bar in Figure 2,
  model-illustration footnote on every figure.
- `.zenodo.json` added (code record related identifier to the
  article, effective at this release).

## v1.0.0 (2026-11-14)

First release of The Agent Telephone Problem.

- `agent_telephone.py`: standard-library simulation library for delegation
  chains, with verifier placement, majority-vote ensembles, and common
  (correlated) failure modes.
- `experiments.py`: the full study, 20,000 seeded runs per configuration.
  - Experiment 1: reliability vs chain length (1 to 30) for per-hop error
    rates of 1, 2, 5, and 10 percent.
  - Experiment 2: verifier placement (none, end, middle, every 5 hops,
    every hop) at chain length 20, for checker catch rates of 0.80 and
    0.95, with the cheapest placement that restores reliability above
    0.90 identified for each catch rate.
  - Experiment 3: majority vote over 1, 3, and 5 parallel chains, with
    independent errors and with a 2 percent common failure mode.
- `results/results.json` plus three figures (PNG).
- `article.md` and `article.pdf`: the accompanying article.
- Licensing: code MIT, article CC-BY 4.0.
