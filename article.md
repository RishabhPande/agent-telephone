# The Agent Telephone Problem: How Small Errors Compound When AI Agents Delegate to Each Other

**Rishabh Pande**
Independent Researcher, North Brunswick, NJ, USA
ORCID: [0009-0004-1901-7109](https://orcid.org/0009-0004-1901-7109)

---

An agent that is right 95 percent of the time sounds reliable. Chain fourteen of them together, each handing its result to the next, and the final answer is right about 49 percent of the time: a coin flip. Nobody in the chain is careless, nobody is broken, and yet the system as a whole has quietly become a guessing machine. This article measures that collapse, finds the cheapest fix, and shows why the two most popular remedies, more checkers and more copies, behave in ways that are not obvious until you run the numbers.

## The telephone game, now played by software

In the children's game of telephone, a sentence is whispered from player to player, and the fun is in how garbled it is when it reaches the end. Multi-agent AI systems play a serious version of the same game. A planner agent breaks a job into pieces. A research agent gathers material and passes a summary along. A coding agent works from the summary, a testing agent works from the code, a writing agent works from the test results. Each handoff is a whisper. Each agent is good, often very good. The question nobody asks loudly enough is: good multiplied by what?

The industry conversation about agent reliability is mostly about single agents: benchmark scores, error rates, hallucination rates for one model doing one task. But deployed systems are chains. Procurement pipelines, customer support escalations, software development crews, data analysis workflows: the output of one agent is the input of the next, and errors do not politely reset at each step. An early mistake becomes the next agent's ground truth. The receiving agent cannot tell a corrupted input from a clean one, so it builds, confidently and competently, on sand.

Picture a concrete chain. A customer writes to a support system. A triage agent classifies the problem. A retrieval agent assembles the account history. A diagnosis agent decides what is wrong. A policy agent checks what the company is allowed to do about it. A drafting agent writes the reply, and a final agent sends it. Six agents, each one good at its job. If each handoff carries a 5 percent chance of a subtle corruption, a fact dropped here, a number transposed there, a caveat lost in a summary, the reply that reaches the customer is fully right only about three times in four. Nobody made a dramatic mistake. The system simply multiplied.

This is not a new shape of problem. Engineers who design communication systems have known since Shannon that errors compound across noisy links, and political science has known since Condorcet that voting helps only under certain conditions. What is new is that we are now building long chains of probabilistic components, on purpose, at scale, often without measuring the one number that matters: the probability that the result at the end of the chain is still right.

## A deliberately simple model

The model here is small enough to hold in your head, and that is the point. A result starts out correct. It passes through a chain of agents, one handoff at a time. At each handoff, the receiving agent corrupts the result with probability p, independently of every other handoff. Once corrupted, the result stays corrupted as it travels, because downstream agents have no way to know. Reliability is simply the probability that the result coming out of the end of the chain is still correct.

Three remedies get tested against this decay:

- **Verifiers.** A checker sits after certain handoffs and inspects the passing result. If the result is wrong, the checker catches and repairs it with probability q. Verifiers stand in for reviewer agents, test suites, human approval steps, and validation tools.
- **Redundancy.** Several chains run in parallel and a majority vote decides the final answer.
- **Nothing.** The default design of most real systems: build the chain, admire each agent's individual accuracy, ship it.

The model also includes one uncomfortable ingredient: a common failure mode. With probability c, a run is doomed from the start because the shared context is wrong: the brief was misread, the source document is bad, the tool everyone calls is returning nonsense. In that case every agent faithfully passes along the same wrong result, and verifiers check it against the same wrong reference, so nothing downstream can catch it. Anyone who has watched a team of smart people execute a flawed plan flawlessly will recognize the pattern.

Everything was simulated with 20,000 runs per configuration, fixed seeds, and plain Python. For the plain chain, the simulation can be checked against the exact formula, reliability equals (1 - p) raised to the chain length, and across all 120 configurations tested the simulated values never differed from the formula by more than 0.007. The code is short, public, and linked at the end of this article.

## Result 1: the chain is the multiplier

The first experiment varies chain length from 1 to 30 agents and per-hop error rates from 1 percent to 10 percent. The pattern is exponential decay, and it is merciless.

![Figure 1: Reliability versus chain length](results/fig1_reliability_curves.png)

At a 5 percent error rate per handoff, which is a flattering error rate for real agent work, reliability falls from 0.78 after 5 agents, to 0.60 after 10, to 0.49 after 14, to 0.36 after 20, to 0.21 after 30. Read that middle number again: a chain of twenty 95-percent-accurate agents delivers the right answer barely a third of the time.

Even excellent agents do not save you. At a 1 percent error rate per handoff, a 20-agent chain is right 82 percent of the time and a 30-agent chain 74 percent: good, but far from the 99 percent the individual components advertise. At a 2 percent error rate, a 30-agent chain is at 0.55, within sight of the coin flip line. At a 10 percent error rate, the chain is effectively broken almost immediately: 0.35 by 10 agents, 0.12 by 20, 0.04 by 30.

It helps to flip the question around and ask how much chain you can afford. Suppose your target is 90 percent end-to-end reliability with no checkers. At a 5 percent error rate per handoff, the simulation gives 0.90 at two handoffs and 0.85 at three: your budget is two agents deep. At a 2 percent error rate, you can afford five handoffs (0.91) before slipping under target. Even at a 1 percent error rate, ten handoffs land at 0.90 and eleven put you under. Teams routinely sketch architectures with a dozen specialized agents and per-agent accuracies in the low nineties. Multiplied honestly, those sketches describe systems that fail most of the time. The chain length is a budget, and most teams are spending it without looking at the balance.

The lesson is arithmetic, not pessimism. Reliability of a chain is the product of the reliabilities of its links, and products shrink. Any architecture review that quotes per-agent accuracy without multiplying it out is telling a comforting story instead of a true one. If your workflow has fourteen handoffs, your system's accuracy is not the average of your agents' accuracies. It is closer to a coin flip, unless you designed something that interrupts the decay.

## Result 2: put the checker at the end

The second experiment takes the grim case, 20 agents at a 5 percent error rate, reliability 0.35 with no checking, and asks where a verifier does the most good. Verifiers were placed in five ways: nowhere, after the final agent only, halfway only, every 5 hops, and after every hop. Two checker qualities were tested, catching 80 percent or 95 percent of the errors they inspect. Each placement has a cost, counted as the number of checks performed per run.

![Figure 2: Verifier placement](results/fig2_verifier_placement.png)

The results contain a surprise. With a strong checker (q = 0.95):

| Placement | Checks per run | Reliability |
|---|---|---|
| None | 0 | 0.354 |
| Middle only | 1 | 0.584 |
| End only | 1 | 0.968 |
| Every 5 hops | 4 | 0.989 |
| Every hop | 20 | 0.997 |

A checker in the middle and a checker at the end cost exactly the same, one check per run, and the end checker is worth 0.97 while the middle checker is worth 0.58. The reason is simple once you see it: an end checker gets a shot at every error the chain made, while a middle checker only sees errors from the first half, and everything after it compounds unguarded. Placement beats quantity. One well-placed check outperforms a badly placed one by a margin that no amount of mid-chain enthusiasm closes.

Checking every hop is best, at 0.997, but look at the price: twenty checks to buy the last 0.03 over the single end check. Checking every 5 hops, four checks, lands at 0.989. The practical shape of the answer is: verify at the end first, then add checkpoints only where the remaining risk justifies them.

Checker quality changes the cheapest sufficient design. With a weaker checker (q = 0.80), a single end check reaches only 0.868, short of a 0.90 reliability target. The cheapest placement that clears 0.90 at that quality is every 5 hops, at 0.950 with four checks. So the honest rule is two-part: the end of the chain is the highest-value place to check, and how much more checking you need depends on how good your checker actually is. A mediocre checker needs colleagues; a great one needs a good seat.

One more subtlety is worth naming. An error caught late is still caught, because in this model errors sit still once made: they do not spawn new errors. Real agent errors sometimes do spawn, which is an argument for intermediate checkpoints in systems where a wrong intermediate result causes expensive or irreversible actions. The model says where checking pays for correctness of the final answer. Safety of the journey is a separate, legitimate reason to check along the way.

## Result 3: redundancy amplifies, and correlation caps

The third experiment tries the other folk remedy: do not trust one chain, run several and vote. Three and five parallel chains, each 20 agents at a 5 percent error rate, majority vote, compared against a single chain at 0.358.

![Figure 3: Redundancy and correlation](results/fig3_redundancy.png)

The vote makes things worse. Three chains vote their way to 0.293, and five chains to 0.245. This is not a bug; it is the oldest theorem in voting theory doing its job. Majority vote pushes outcomes away from 50 percent in whichever direction the individual voter already leans. A chain that is right 36 percent of the time is a voter who is usually wrong, and assembling more usually-wrong voters produces a committee that is wrong with greater confidence. Redundancy is an amplifier, not a repair kit. It earns its keep only when a single chain is already better than a coin flip, in which case the same mathematics works in your favor.

Correlation then takes its quiet cut. When 2 percent of runs share a common failure mode, a bad brief or a poisoned source that every chain reads, reliability slips from 0.358 to 0.351 for one chain, from 0.293 to 0.287 for three, and from 0.245 to 0.244 for five. The drops look small only because this chain was already weak. The structural point is bigger than these numbers: a common failure mode puts a hard ceiling on redundancy. No matter how many chains you run, reliability cannot exceed 1 - c, because the doomed fraction votes wrong in perfect unison. A thousand copies of the same misunderstanding are still a misunderstanding. Diversity that shares the same context, the same tools, and the same source documents is not diversity where it counts.

## What to do with this

Four working rules fall out of the numbers:

1. **Count your handoffs and multiply.** If a workflow passes work through L agents with per-step accuracy a, the ceiling on end-to-end accuracy is roughly a to the power L. Put that number in the design document, not the per-agent benchmark.
2. **Spend your first checker at the end.** One verification step after the final agent, before the result is used, is the cheapest large reliability gain available. In the tested configuration it took a 20-agent chain from 0.35 to 0.97 for the price of a single check.
3. **Add intermediate checkpoints for weak checkers and dangerous middles.** If your checker catches only 80 percent, distribute checks along the chain. If a mid-chain step can send money, delete data, or message a customer, check before it for safety reasons that this correctness model does not price in.
4. **Do not vote with broken chains.** Fix the single chain first, with placement and checker quality. Add parallel redundancy only once one chain beats a coin flip, and spend real effort on making the copies genuinely different, different context and sources included, or the common failure mode will set your ceiling.

None of this requires exotic measurement to apply. Your p is estimable from logs: sample completed runs, grade the intermediate artifacts handoff by handoff, and count how often a clean input becomes a corrupted output at each step. Your q is estimable the same way: seed known errors into the input of your checker, whether it is a reviewer agent, a test suite, or a human, and count how many it catches. Most teams who run these two audits for the first time find that p is worse than the marketing benchmark and q is worse than the demo suggested, which is exactly why the multiplication in rule 1 should use audited numbers rather than brochure numbers.

## Limitations, stated plainly

This is a simulation of a deliberately simple model, and its numbers should be read as arithmetic illustrations, not measurements of any real system. Four simplifications matter most. First, errors are absorbing: a corrupted result never heals on its own and never gets worse in kind, while real agent errors can mutate, partially cancel, or occasionally be noticed and fixed by a downstream agent's common sense. Second, every hop has the same error probability, while real chains mix careful and sloppy steps. Third, hop errors are independent except for the single common failure mode; real systems have richer correlation structures, shared models, shared prompts, shared tools, that this model compresses into one number. Fourth, the result is binary, right or wrong, while real outputs degrade by degrees. None of these simplifications rescue long chains: richer models change the exact curve, not the direction of the multiplication. But anyone citing the specific figures here as properties of a particular product or framework would be overclaiming, and this article does not.

## Run it yourself

The full simulation is about 200 lines of standard-library Python with no dependencies, and the study script runs in seconds:

```
python3 experiments.py
```

That regenerates every number and figure in this article from fixed seeds. The library, `agent_telephone.py`, exposes the chain, verifier, and ensemble simulations so you can plug in your own chain lengths, error rates, checker placements, and correlation levels, and find out what your architecture multiplies out to before your users do.

Code and article: the GitHub repository linked from the Zenodo record of this article. License: code MIT, article CC-BY 4.0.

## Notes and references

- Condorcet, M. de (1785). *Essai sur l'application de l'analyse à la probabilité des décisions rendues à la pluralité des voix.* The original statement of the jury theorem behind Result 3.
- Shannon, C. E. (1948). "A Mathematical Theory of Communication." *Bell System Technical Journal* 27. The original treatment of error across noisy channels.
- All simulation results: `results/results.json` in the accompanying repository, generated by `experiments.py` with base seed 20261114 and 20,000 runs per configuration.
