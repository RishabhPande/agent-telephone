# Zenodo deposit metadata: article

Paste-ready field values for the Zenodo deposit of the ARTICLE
(`article.pdf`). The code archive DOI comes from the GitHub release of
this repository; fill the placeholders after that release is archived,
then cross-link the two records.

## Upload type

```
Publication
```

## Publication type

```
Preprint
```

## Title

```
The Agent Telephone Problem: How Small Errors Compound When AI Agents Delegate to Each Other
```

## Author

- Name: `Pande, Rishabh`
- Affiliation: `Independent Researcher, North Brunswick, NJ, USA`
- ORCID: `0009-0004-1901-7109`

## Description (abstract)

```
An agent that is right 95 percent of the time sounds reliable. Chain
fourteen of them together, each handing its result to the next, and the
final answer is right about 49 percent of the time: a coin flip. This
article measures that collapse with a small, fully reproducible
simulation (20,000 seeded runs per configuration, standard-library
Python). At a 5 percent error rate per handoff, end-to-end reliability
falls from 0.78 after 5 agents to 0.36 after 20 and 0.21 after 30. A
verifier placed at the end of a 20-agent chain restores reliability to
0.97 at the cost of a single check per run, while the same verifier
placed in the middle reaches only 0.58: placement beats quantity. The
cheapest placement that restores reliability above 0.90 depends on
checker quality: one end check for a strong checker (catch rate 0.95),
checks every 5 hops for a weaker one (0.80). Majority-vote redundancy
over parallel chains amplifies rather than repairs: chains that are
individually right 36 percent of the time vote their way down to 0.29
(3 chains) and 0.25 (5 chains), and a 2 percent common failure mode
caps what redundancy can achieve at any scale. The article closes with
four design rules for multi-agent systems and a plain statement of the
model's limitations.
```

## Keywords

```
agentic AI
multi-agent systems
reliability
error propagation
delegation chains
agent verification
simulation
```

## License

```
Creative Commons Attribution 4.0 International (CC-BY 4.0)
```

## Publication date

```
2026-11-14
```

## Language

```
English
```

## Version

```
1.0.0
```

## Related identifiers

Fill in after the GitHub release of the code is archived on Zenodo:

- Identifier: `https://doi.org/[CODE DOI - TO BE FILLED AFTER ZENODO RELEASE OF THE GITHUB REPOSITORY]`
- Relation: `is supplemented by`
- Resource type of the related item: `Software`

And on the code record, point back:

- Identifier: `https://doi.org/[ARTICLE DOI - TO BE FILLED AFTER THIS DEPOSIT]`
- Relation: `is supplement to`
- Resource type of the related item: `Publication / Preprint`

## Deposit notes (not form fields)

- This deposit is the article only (`article.pdf`). The code lives in
  the GitHub repository and gets its own Zenodo record via the GitHub
  release integration, so the two records cross-link as above.
- The article is a named deposit on purpose; it is not anonymized.
- Code license is MIT (repository `LICENSE`); the article is CC-BY 4.0.
