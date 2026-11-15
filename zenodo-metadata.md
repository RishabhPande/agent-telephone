# Zenodo deposit metadata: article

Field values for the Zenodo deposit of the ARTICLE (`article.pdf`),
as published. Article record: https://zenodo.org/records/24235779
(DOI 10.5281/zenodo.24235779; all-versions DOI 10.5281/zenodo.24235778).
The code archive DOI comes from the GitHub release of this repository,
and the two records cross-link as listed under Related identifiers.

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

On the article record (10.5281/zenodo.24235779):

- Identifier: `https://doi.org/10.5281/zenodo.24235750`
- Relation: `is supplemented by`
- Resource type of the related item: `Software`
- (This is the code record's concept DOI; the v1.0.0 version DOI is
  10.5281/zenodo.24235751.)

- Identifier: `https://github.com/RishabhPande/agent-telephone`
- Relation: `is supplemented by`
- Resource type of the related item: `Software`

On the code record, pointing back:

- Identifier: `https://doi.org/10.5281/zenodo.24235779`
- Relation: `is supplement to`
- Resource type of the related item: `Publication / Preprint`

## Revision note (added 2026-11-14)

A v1.1.0 scientific revision of the article is prepared in this
repository (Related work section, exact analytical values as the
headline numbers, two added experiments, automated validation). The
published v1.0.0 deposit described above is unchanged and remains the
archived version of record; this file documents that deposit as
published, including its original abstract wording. If a v1.1.0
deposit is made, it should be a new version of the same record with
its own updated metadata.

## Deposit notes (not form fields)

- This deposit is the article only (`article.pdf`). The code lives in
  the GitHub repository and gets its own Zenodo record via the GitHub
  release integration, so the two records cross-link as above.
- The article is a named deposit on purpose; it is not anonymized.
- Code license is MIT (repository `LICENSE`); the article is CC-BY 4.0.
