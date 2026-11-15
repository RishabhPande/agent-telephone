# Release notes

## v1.1.1 (prepared, not yet released)

Citation and metadata patch on v1.1.0. **No results changed**: no
experiment was re-run and `results/results.json` is byte-identical
to v1.1.0.

- Closest prior work added: Zhu (2025), "The Agent Telephone Game"
  (Zenodo, DOI 10.5281/zenodo.18108481), is now cited first in
  Related work, with the overlap in name, framing, and exponential
  decay acknowledged plainly, and the difference stated: this
  article adds the correcting-verifier placement and cost analysis.
  This also corrects the v1.1.0 revision process, which had
  reported that no work with that title could be verified; it
  exists, and it now leads the section.
- Reference corrections: the Perez et al. title is corrected to
  "When LLMs Play the Telephone Game: Cultural Attractors as
  Conceptual Tools to Evaluate LLMs in Multi-turn Settings"; the
  Hallucination Snowball reference now credits both authors,
  Singh and Pawar.
- The code archive's related identifier to the article now uses
  the article concept DOI (10.5281/zenodo.24235778) instead of the
  v1.0.0 version DOI, so future code releases always point at the
  latest article version.
- README citation and Versions sections refreshed to distinguish
  the current versions (concept DOIs, v1.1.1) from the original
  v1.0.0 release.
- Abstract strengthened with the high-false-positive qualification,
  scoped to the tested model and settings.
- Numerical precision standardized: exact values at four decimal
  places, Monte Carlo estimates at three decimals with standard
  errors.

## v1.1.0 (2026-11-14)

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
