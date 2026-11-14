"""The Agent Telephone Problem: a tiny simulation library.

When AI agents delegate to each other, each agent hands its result to the
next one, like players in a game of telephone. This library models what
happens to reliability along such a chain.

Model
-----
A result starts out correct. It passes through a chain of ``length`` agents
(hops). At each hop, the receiving agent corrupts the result with
probability ``p``, independently of the other hops. A corrupted result
stays corrupted as it travels (the error is *absorbing*) unless a verifier
catches it.

A *verifier* sits after chosen hops. When the result passes a verifier, the
verifier inspects it: if the result is wrong, the verifier catches the
error with probability ``q`` and restores the correct result. Verifiers are
the model's version of a checker agent, a review step, or a test suite.

A *common failure mode* (probability ``c`` per run) models correlated
trouble: the shared context, prompt, tool, or source document is wrong, so
every agent faithfully passes along the same wrong result and verifiers
check it against the same wrong reference. Nothing downstream can catch
it. Common failure modes defeat both verifiers and redundancy.

*Redundancy* runs ``m`` independent chains in parallel and takes a
majority vote of their final results.

Everything here is standard library only, and every simulation takes an
explicit seed so results reproduce exactly.

Author: Rishabh Pande (ORCID 0009-0004-1901-7109), MIT license.
"""

import random

__all__ = [
    "run_chain",
    "chain_reliability",
    "ensemble_reliability",
    "exact_chain_reliability",
    "positions_end",
    "positions_middle",
    "positions_every",
    "positions_every_hop",
]


def positions_end(length):
    """Verifier positions for a single checker after the final hop."""
    return frozenset({length})


def positions_middle(length):
    """Verifier positions for a single checker halfway along the chain."""
    return frozenset({max(1, length // 2)})


def positions_every(length, k):
    """Verifier positions after every k hops, including the final hop."""
    if k < 1:
        raise ValueError("k must be at least 1")
    positions = set(range(k, length + 1, k))
    positions.add(length)
    return frozenset(positions)


def positions_every_hop(length):
    """Verifier positions after every hop."""
    return frozenset(range(1, length + 1))


def run_chain(length, p, rng, verifier_positions=frozenset(), q=0.0,
              doomed=False):
    """Simulate one delegation chain.

    Parameters
    ----------
    length : int
        Number of hops (agents the result passes through).
    p : float
        Probability that a single hop corrupts a correct result.
    rng : random.Random
        Random number generator, supplied by the caller for seeding.
    verifier_positions : container of int
        Hops after which a verifier inspects the result.
    q : float
        Probability that a verifier catches (and repairs) a wrong result.
    doomed : bool
        True if this run has a common failure mode. The result is wrong
        from the start, verifiers check against the same wrong reference
        and cannot catch it, so the run ends wrong no matter what.

    Returns
    -------
    (correct, checks) : (bool, int)
        Whether the final result is correct, and how many verifier
        checks were performed along the way.
    """
    checks = sum(1 for pos in verifier_positions if 1 <= pos <= length)
    if doomed:
        return False, checks
    wrong = False
    last_verifier = max(verifier_positions) if verifier_positions else 0
    rand = rng.random
    for hop in range(1, length + 1):
        if not wrong and rand() < p:
            wrong = True
        if wrong and hop in verifier_positions and rand() < q:
            wrong = False
        if wrong and hop >= last_verifier:
            # Absorbing state with no verifier left that could repair it.
            break
    return (not wrong), checks


def chain_reliability(length, p, n, seed, verifier_positions=frozenset(),
                      q=0.0, c=0.0):
    """Monte Carlo reliability of one chain over ``n`` seeded runs.

    ``c`` is the probability that a run has a common failure mode.
    Returns a dict with the reliability estimate, the mean number of
    verifier checks per run, and the run count.
    """
    rng = random.Random(seed)
    correct = 0
    checks_total = 0
    for _ in range(n):
        doomed = c > 0.0 and rng.random() < c
        ok, checks = run_chain(length, p, rng, verifier_positions, q, doomed)
        correct += ok
        checks_total += checks
    return {
        "reliability": correct / n,
        "mean_checks": checks_total / n,
        "n": n,
    }


def ensemble_reliability(length, p, m, n, seed, c=0.0):
    """Monte Carlo reliability of ``m`` parallel chains with majority vote.

    Each of the ``n`` trials runs ``m`` independent chains of the given
    length and hop error probability, then takes a majority vote of the
    final results. With probability ``c`` a trial has a common failure
    mode and every chain shares the same wrong result, so the vote is
    wrong too. Returns the fraction of trials whose vote is correct.
    """
    if m < 1 or m % 2 == 0:
        raise ValueError("m must be a positive odd number")
    rng = random.Random(seed)
    wins = 0
    for _ in range(n):
        if c > 0.0 and rng.random() < c:
            continue
        votes = 0
        for _ in range(m):
            ok, _checks = run_chain(length, p, rng)
            votes += ok
        if 2 * votes > m:
            wins += 1
    return wins / n


def exact_chain_reliability(length, p):
    """Exact reliability of a plain chain with no verifiers: (1 - p) ** length.

    Useful as a ground truth check on the Monte Carlo estimates.
    """
    return (1.0 - p) ** length
