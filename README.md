![The Agent Telephone Problem](docs/hero.png)

**An agent that is right 95 percent of the time becomes a coin flip after about 14 handoffs, unless someone in the chain checks the work.**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24235750.svg)](https://doi.org/10.5281/zenodo.24235750)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Article: CC BY 4.0](https://img.shields.io/badge/Article-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

When AI agents delegate to each other, each one hands its result to the next, like players in a game of telephone. This repository contains a tiny simulation study of how small per-agent errors compound along a delegation chain, where verifier (checker) agents do the most good, and why majority-vote redundancy can make a weak chain worse instead of better.

> **Scope note.** This is a stylized model, studied by exact formula and by Monte Carlo simulation. Nothing here is a measurement of any deployed LLM agent system. The numbers are properties of the model; the article's Related work section covers the studies that do measure real systems, and its limitations section states where the model departs from them.

![Reliability collapses as delegation chains grow](results/fig1_reliability_curves.png)

## Headline findings

All headline values below are the model's **exact** analytical values. Monte Carlo estimates with standard errors (20,000 seeded runs per configuration) are in `results/results.json`, and `validate.py` confirms every estimate agrees with its exact value within 3 standard errors.

- At a 5 percent error rate per handoff, reliability falls to **0.4877 at 14 agents** and **0.3585 at 20 agents**. The chain multiplies; it does not average.
- **Placement beats quantity.** One verifier at the end of a 20-agent chain (1 check per run) lifts reliability from 0.3585 to **0.9679**. The same single verifier placed in the middle only reaches 0.5867. This holds in the model where the checker detects *and correctly repairs* errors against a correct reference, errors stay detectable until the end, and every check costs the same; the article's sensitivity appendix shows which parts survive when repair is imperfect, checks can damage clean work, or later checks cost more.
- **Redundancy amplifies.** Majority vote over 3 or 5 chains that are individually right 0.3585 of the time scores 0.2934 and 0.2485: worse, not better. Voting helps only chains that already beat a coin flip (and only while the copies fail independently enough), and a shared (correlated) failure mode caps what redundancy can ever achieve.

| Headline result (exact) | Value |
|---|---|
| Reliability after 14 agents (p = 0.05 per hop) | 0.4877, a coin flip |
| Reliability after 20 agents (p = 0.05 per hop) | 0.3585 |
| One checker at the end (catch-and-repair rate 0.95, 1 check per run) | 0.9679 |
| One checker in the middle (catch-and-repair rate 0.95, 1 check per run) | 0.5867 |
| Majority vote over 1 / 3 / 5 chains (independent errors) | 0.3585 / 0.2934 / 0.2485 |

## Run it yourself

No dependencies for the simulation (Python 3 standard library only). Matplotlib is needed only to redraw the figures.

```bash
python3 experiments.py
python3 validate.py
```

This regenerates `results/results.json` and all three figures from fixed seeds (base seed 20261114, 20,000 runs per configuration) in a few seconds. `validate.py` then checks every Monte Carlo estimate in the results against its exact analytical value and fails if any disagrees by more than 3 standard errors (it currently passes on all 157 configurations). To redraw the figures and the hero banner from the existing results without re-running the study:

```bash
python3 figures.py
```

## What is in this repository

| File | Contents |
|---|---|
| `article.md` / `article.pdf` | The article: "The Agent Telephone Problem: How Small Errors Compound When AI Agents Delegate to Each Other" |
| `agent_telephone.py` | The simulation library: chains, verifiers, majority-vote ensembles, common failure modes, plus the exact analytical formulas |
| `experiments.py` | The study script: Experiments 1 to 5, results and figures |
| `validate.py` | Analytical validation: compares every Monte Carlo estimate in `results/results.json` against its exact value (3 standard error tolerance) |
| `figures.py` | The plotting script: redraws all figures and `docs/hero.png` from `results/results.json` in one house style |
| `docs/hero.png` | The banner image at the top of this README |
| `results/results.json` | Every number reported in the article, with exact values and standard errors |
| `results/fig1_reliability_curves.png` | Reliability vs chain length |
| `results/fig2_verifier_placement.png` | Verifier placement and cost |
| `results/fig3_redundancy.png` | Redundancy, independent vs correlated errors |
| `zenodo-metadata.md` | Deposit metadata for the article's Zenodo record |
| `.zenodo.json` | Zenodo metadata for the code archive, including the related identifier to the article record |
| `CHANGELOG.md` | Version history, including what changed in each release |

## Using the library

```python
import agent_telephone as at

# One checker at the end of a 20-agent chain, 5 percent hop error rate
est = at.chain_reliability(20, 0.05, n=20000, seed=42,
                           verifier_positions=at.positions_end(20), q=0.95)
print(est["reliability"])  # Monte Carlo estimate, about 0.968
```

## Links

- **GitHub repository:** https://github.com/RishabhPande/agent-telephone
- **Releases:** https://github.com/RishabhPande/agent-telephone/releases
- **Article (Zenodo):** concept DOI [10.5281/zenodo.24235778](https://doi.org/10.5281/zenodo.24235778) (always resolves to the latest version; current version v1.1.1)
- **Code (Zenodo):** concept DOI [10.5281/zenodo.24235750](https://doi.org/10.5281/zenodo.24235750) (always resolves to the latest release; current release v1.1.1)

## Versions

- **v1.1.1 (current)** is a citation and metadata patch on v1.1.0: the closest prior work (Zhu's "The Agent Telephone Game") is now cited with the overlap acknowledged, two reference entries are corrected, the code archive's link to the article now uses the article concept DOI, and numerical precision is standardized. No results changed. Cite it through the concept DOIs above, which always resolve to the latest version.
- **v1.1.0** is the scientific revision: a Related work section, exact analytical values quoted as the headline numbers (Monte Carlo estimates kept, with standard errors, as validation), two added experiments (heterogeneous hop quality; sensitivity to imperfect repair, false-positive checks, and unequal checking costs), and an automated validation script. Archived on Zenodo (code DOI [10.5281/zenodo.24236777](https://doi.org/10.5281/zenodo.24236777); article DOI [10.5281/zenodo.24236782](https://doi.org/10.5281/zenodo.24236782)). No v1.0.0 result changed value in the revision; one conclusion is qualified (checking every hop is best only while checks rarely damage clean work).
- **v1.0.0 (original release)** is the first published version of the paper and code. It is archived on Zenodo (code DOI [10.5281/zenodo.24235751](https://doi.org/10.5281/zenodo.24235751); article DOI [10.5281/zenodo.24235779](https://doi.org/10.5281/zenodo.24235779)) and tagged in this repository. To reproduce the originally published article exactly, check out the `v1.0.0` tag.

See `CHANGELOG.md` for what changed in each version and `RELEASE_NOTES.md` for release summaries.

## License

Code: MIT (see `LICENSE`). Article: CC-BY 4.0.

## Citation

To cite the article, use its concept DOI, which always resolves to the latest version (current version v1.1.1):

Pande, R. (2026). *The Agent Telephone Problem: How Small Errors Compound When AI Agents Delegate to Each Other.* Zenodo. https://doi.org/10.5281/zenodo.24235778

BibTeX:

```bibtex
@article{pande2026agenttelephone,
  author  = {Pande, Rishabh},
  title   = {The Agent Telephone Problem: How Small Errors Compound When AI Agents Delegate to Each Other},
  year    = {2026},
  doi     = {10.5281/zenodo.24235778}
}
```

To cite the code, use the Zenodo software record's concept DOI: https://doi.org/10.5281/zenodo.24235750 (current release v1.1.1; v1.1.0: 10.5281/zenodo.24236777). See also `CITATION.cff`.

The original v1.0.0 release has its own version DOIs, kept for citing that first published version exactly: article 10.5281/zenodo.24235779, code 10.5281/zenodo.24235751.
