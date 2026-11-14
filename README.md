# The Agent Telephone Problem

**An agent that is right 95 percent of the time becomes a coin flip after about 14 handoffs, unless someone in the chain checks the work.**

When AI agents delegate to each other, each one hands its result to the next, like players in a game of telephone. This repository contains a tiny simulation study of how small per-agent errors compound along a delegation chain, where verifier (checker) agents do the most good, and why majority-vote redundancy can make a weak chain worse instead of better.

![Reliability collapses as delegation chains grow](results/fig1_reliability_curves.png)

## Headline findings

- At a 5 percent error rate per handoff, reliability falls to **0.49 at 14 agents** and **0.36 at 20 agents**. The chain multiplies; it does not average.
- **Placement beats quantity.** One verifier at the end of a 20-agent chain (1 check per run) lifts reliability from 0.35 to **0.97**. The same single verifier placed in the middle only reaches 0.58.
- **Redundancy amplifies.** Majority vote over 3 or 5 chains that are individually right 36 percent of the time scores 0.29 and 0.25: worse, not better. Voting helps only chains that already beat a coin flip, and a shared (correlated) failure mode caps what redundancy can ever achieve.

## Run it yourself

No dependencies for the simulation (Python 3 standard library only). Matplotlib is needed only to redraw the figures.

```bash
python3 experiments.py
```

This regenerates `results/results.json` and all three figures from fixed seeds (base seed 20261114, 20,000 runs per configuration) in a few seconds.

## What is in this repository

| File | Contents |
|---|---|
| `article.md` / `article.pdf` | The article: "The Agent Telephone Problem: How Small Errors Compound When AI Agents Delegate to Each Other" |
| `agent_telephone.py` | The simulation library: chains, verifiers, majority-vote ensembles, common failure modes |
| `experiments.py` | The study script: Experiments 1 to 3, results and figures |
| `results/results.json` | Every number reported in the article |
| `results/fig1_reliability_curves.png` | Reliability vs chain length |
| `results/fig2_verifier_placement.png` | Verifier placement and cost |
| `results/fig3_redundancy.png` | Redundancy, independent vs correlated errors |
| `zenodo-metadata.md` | Deposit metadata for the article's Zenodo record |

## Using the library

```python
import agent_telephone as at

# One checker at the end of a 20-agent chain, 5 percent hop error rate
est = at.chain_reliability(20, 0.05, n=20000, seed=42,
                           verifier_positions=at.positions_end(20), q=0.95)
print(est["reliability"])  # about 0.97
```

## License

Code: MIT (see `LICENSE`). Article: CC-BY 4.0.

## Citation

Pande, R. (2026). *The Agent Telephone Problem: How Small Errors Compound When AI Agents Delegate to Each Other.* Zenodo. DOI: TO BE FILLED AFTER ZENODO RELEASE.

BibTeX:

```bibtex
@article{pande2026agenttelephone,
  author  = {Pande, Rishabh},
  title   = {The Agent Telephone Problem: How Small Errors Compound When AI Agents Delegate to Each Other},
  year    = {2026},
  doi     = {TO BE FILLED AFTER ZENODO RELEASE}
}
```
