# Release notes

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
