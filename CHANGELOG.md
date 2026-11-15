# Changelog

## v1.1.0 (prepared, not yet released)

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
