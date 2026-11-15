# Changelog

## v1.1.1 (prepared, not yet released)

Citation and metadata patch. **No results changed**: no experiment
was re-run, and `results/results.json` is byte-identical to v1.1.0.

- Closest prior work: Zhu, H. (2025), "The Agent Telephone Game:
  Progressive Precision Loss in Multi-Step Chains Due to
  Information Compression" (Zenodo, DOI 10.5281/zenodo.18108481),
  added as the first entry of the Related work section and of the
  reference list. The overlap is acknowledged plainly: the
  telephone-game name and framing for agent chains, and the
  exponential decay of fidelity with chain length, are Zhu's
  before they are this article's. What this article adds beyond
  Zhu is the correcting-verifier placement and cost analysis,
  stated exactly. Honest correction: the v1.1.0 revision reported
  that no work titled "The Agent Telephone Game" could be
  verified and cited a substitute. That was wrong; the work
  exists, and it is now cited directly.
- Perez et al. reference title corrected to "When LLMs Play the
  Telephone Game: Cultural Attractors as Conceptual Tools to
  Evaluate LLMs in Multi-turn Settings" (arXiv:2407.04503).
- Singh reference corrected to both authors, Singh and Pawar
  (arXiv:2608.14588); in-text citations updated to match.
- `.zenodo.json`: the code record's related identifier now points
  to the article concept DOI (10.5281/zenodo.24235778) instead of
  the v1.0.0 article version DOI, so every future code release
  links to the always-latest article version.
- README: citation section and Versions section refreshed. The
  current paper and code are cited through their concept DOIs
  (latest version v1.1.1); the original v1.0.0 release is listed
  separately with its version DOIs as the first published version.
  `CITATION.cff` version bumped to 1.1.1.
- Abstract: one sentence added, scoped to the tested model and
  settings: in the tested high-false-positive setting, checking
  every hop performs worse than a single end check.
- Numerical precision standardized across the article and README:
  exact analytical values at four decimal places throughout;
  Monte Carlo estimates at three decimals, always labeled and
  paired with their standard errors.

## v1.1.0 (2026-11-14)

Scientific revision of the article and the study. **No previously
reported result changed value**: every Monte Carlo estimate from
v1.0.0 is reproduced byte-identically by the same seeds. What changed
is the presentation of results (exact analytical values are now the
headline numbers, with the Monte Carlo estimates kept as validation),
the framing, and the coverage. Headline numbers quoted as exact
values differ from the v1.0.0 Monte Carlo point estimates by at most
0.007, inside Monte Carlo error. **One conclusion is qualified**:
"checking every hop is best" holds only while checks rarely damage
clean work; at a 10 percent false-positive rate a single end check
beats checking every hop (see the article's sensitivity appendix).

- Article: new Related work section (telephone-game transmissions in
  LLMs, compositional reliability, correlated monitor failures, the
  MAST failure taxonomy, measured error propagation), with an
  explicit positioning statement: error compounding and the
  telephone-game framing are prior work; the contribution is the
  correcting-verifier placement and cost analysis.
- Article: the simulation-versus-real-world distinction is now stated
  in the abstract, the conclusions, and every figure caption.
- Model: q is now defined explicitly as the probability of detecting
  AND correctly repairing an error using a correct reference, with a
  discussion of when a correct reference is available and when
  obtaining one is the hard part; the equal-cost-per-check assumption
  is stated where costs are compared; the limitation that basic-model
  verifiers never damage clean work is stated and then relaxed in the
  appendix.
- Results: exact analytical formulas (plain chain, verifier segment
  recursion, majority vote) are presented alongside the Monte Carlo
  estimates throughout. The 20-hop, p = 0.05, no-checker baseline is
  unified as the exact 0.3585 everywhere. Results tables report Monte
  Carlo standard errors.
- New Experiment 4 (heterogeneous per-hop error rates): the end-check
  recommendation survives, and is shown to hold for any arrangement
  of per-hop rates; a middle check's value swings from 0.39 to 0.88
  depending on where the unreliable hops sit.
- New Experiment 5 (sensitivity): imperfect repair (rankings hold),
  false-positive checks (at f = 0.10 the every-hop ranking flips; the
  end check becomes best outright), unequal checking costs (end check
  still most cost-efficient under linear cost growth; break-even
  against the middle check at a cost ratio of about 2.7).
- New `validate.py`: automated analytical validation of every Monte
  Carlo cell against its exact value, 3 standard error tolerance;
  passes on all 157 configurations. Documented in the README run
  instructions.
- Figures: exact curves with Monte Carlo markers in Figure 1;
  Figure 2 shows a single bar for the no-verifier condition and its
  0.90 target annotation is no longer obscured by the legend; 95
  percent intervals added to Figures 2 and 3; every figure carries a
  model-illustration footnote.
- Repository: `.zenodo.json` added so the next archived code release
  carries the related identifier to the article record; README
  distinguishes the archived v1.0.0 release from current main.

## v1.0.0 (2026-11-14)

First release. Simulation library (`agent_telephone.py`), the study
script with Experiments 1 to 3 (chain-length decay, verifier
placement, majority-vote redundancy with a common failure mode),
`results/results.json`, three figures, and the article (`article.md`,
`article.pdf`). Archived on Zenodo: code DOI
10.5281/zenodo.24235751, article DOI 10.5281/zenodo.24235779.
