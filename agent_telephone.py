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
error and restores the correct result with probability ``q``. That ``q``
is a joint probability: the verifier must both *detect* the error and
*correctly repair* it, which presupposes access to a correct reference
(the original specification, a test suite with known expected outputs, a
trusted database). A verifier that detects an error but cannot repair it
does not count toward ``q``. In the basic model a verifier never damages
a correct result; the generalized functions at the end of this module
relax that. Verifiers are the model's version of a checker agent, a
review step, or a test suite.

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

import math
import random
from math import comb

__all__ = [
    "run_chain",
    "chain_reliability",
    "ensemble_reliability",
    "exact_chain_reliability",
    "positions_end",
    "positions_middle",
    "positions_every",
    "positions_every_hop",
    "binomial_se",
    "exact_verifier_reliability",
    "exact_mixed_reliability",
    "exact_ensemble_reliability",
    "run_chain_general",
    "chain_reliability_general",
]


def _check_probabilities(**values):
    """Reject rates such as 5 (meant as 5%) that would give nonsense results."""
    for name, value in values.items():
        if not 0.0 <= value <= 1.0:  # also rejects NaN
            raise ValueError(f"{name} must be a probability between 0 and 1, got {value}")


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
        Probability that a verifier detects a wrong result and correctly
        repairs it, using a correct reference. Detection alone, without
        a correct repair, does not count toward ``q``.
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
    _check_probabilities(p=p, q=q, c=c)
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
    _check_probabilities(p=p, c=c)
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
    _check_probabilities(p=p)
    return (1.0 - p) ** length


def binomial_se(estimate, n):
    """Standard error of a Monte Carlo proportion from ``n`` runs."""
    return math.sqrt(estimate * (1.0 - estimate) / n)


def _segment_recursion(segment_survivals, tail_survival, q, false_positive):
    """Exact end-of-chain correctness probability for a verifier layout.

    ``segment_survivals`` holds, for each verifier in order, the
    probability that a correct result survives the segment of hops
    leading up to that verifier. ``tail_survival`` is the same for the
    hops after the last verifier. A verifier repairs a wrong result
    with probability ``q`` (detect and correctly repair, against a
    correct reference) and damages a correct result with probability
    ``false_positive``.
    """
    a = 1.0  # probability the result is correct at the current point
    for s in segment_survivals:
        b = a * s  # correct just before the verifier
        a = b * (1.0 - false_positive) + (1.0 - b) * q
    return a * tail_survival


def exact_verifier_reliability(length, p, verifier_positions=frozenset(),
                               q=0.0, false_positive=0.0):
    """Exact reliability of a homogeneous chain with verifiers.

    Verifier positions split the chain into segments. Within a segment
    of ``s`` hops a correct result survives with probability
    ``(1 - p) ** s`` (errors are absorbing), then the verifier acts.
    With no verifiers this reduces to ``(1 - p) ** length``.
    """
    _check_probabilities(p=p, q=q, false_positive=false_positive)
    positions = sorted(pos for pos in verifier_positions
                       if 1 <= pos <= length)
    survivals = []
    prev = 0
    for pos in positions:
        survivals.append((1.0 - p) ** (pos - prev))
        prev = pos
    tail = (1.0 - p) ** (length - prev)
    return _segment_recursion(survivals, tail, q, false_positive)


def exact_mixed_reliability(p_list, verifier_positions=frozenset(), q=0.0,
                            false_positive=0.0):
    """Exact reliability when each hop has its own error probability.

    ``p_list[i]`` is the corruption probability of hop ``i + 1``. The
    segment survival probabilities are products of ``1 - p_i`` over the
    hops in each segment.
    """
    _check_probabilities(q=q, false_positive=false_positive, **{f"p_list[{i}]": v for i, v in enumerate(p_list)})
    length = len(p_list)
    positions = sorted(pos for pos in verifier_positions
                       if 1 <= pos <= length)
    survivals = []
    prev = 0
    for pos in positions:
        s = 1.0
        for i in range(prev, pos):
            s *= 1.0 - p_list[i]
        survivals.append(s)
        prev = pos
    tail = 1.0
    for i in range(prev, length):
        tail *= 1.0 - p_list[i]
    return _segment_recursion(survivals, tail, q, false_positive)


def exact_ensemble_reliability(single, m, c=0.0):
    """Exact majority-vote reliability from one chain's reliability.

    ``single`` is the exact reliability of one chain. The vote of ``m``
    independent chains is correct with the binomial tail probability
    ``sum_{k > m/2} C(m, k) single**k (1 - single)**(m - k)``. A common
    failure mode with probability ``c`` dooms every chain at once, so
    the total is scaled by ``1 - c``.
    """
    _check_probabilities(single=single, c=c)
    if m < 1 or m % 2 == 0:
        raise ValueError("m must be a positive odd number")
    total = 0.0
    for k in range(m // 2 + 1, m + 1):
        total += comb(m, k) * single ** k * (1.0 - single) ** (m - k)
    return (1.0 - c) * total


def run_chain_general(rng, p_list, verifier_positions=frozenset(),
                      q_detect=0.0, q_repair=1.0, false_positive=0.0,
                      doomed=False):
    """Simulate one chain with per-hop error rates and a two-stage verifier.

    Generalizes :func:`run_chain` for the robustness and sensitivity
    experiments. Each hop ``i`` corrupts a correct result with
    probability ``p_list[i]``. A verifier after a chosen hop acts as
    follows: if the result is wrong, it detects the error with
    probability ``q_detect`` and, having detected it, restores the
    correct result with probability ``q_repair`` (a failed repair
    leaves the error in place). If the result is correct, the verifier
    damages it with probability ``false_positive`` (a false alarm that
    "repairs" clean work into wrong work). With ``q_detect = q``,
    ``q_repair = 1`` and ``false_positive = 0`` this reduces to the
    basic model's verifier.
    """
    length = len(p_list)
    checks = sum(1 for pos in verifier_positions if 1 <= pos <= length)
    if doomed:
        return False, checks
    wrong = False
    rand = rng.random
    for hop in range(1, length + 1):
        if not wrong and rand() < p_list[hop - 1]:
            wrong = True
        if hop in verifier_positions:
            if wrong:
                if rand() < q_detect and rand() < q_repair:
                    wrong = False
            elif rand() < false_positive:
                wrong = True
    return (not wrong), checks


def chain_reliability_general(p_list, n, seed, verifier_positions=frozenset(),
                              q_detect=0.0, q_repair=1.0,
                              false_positive=0.0, c=0.0):
    """Monte Carlo reliability for the generalized chain model.

    Mirrors :func:`chain_reliability` but takes a per-hop error list
    and the two-stage verifier parameters of :func:`run_chain_general`.
    """
    _check_probabilities(q_detect=q_detect, q_repair=q_repair, false_positive=false_positive, c=c,
                         **{f"p_list[{i}]": v for i, v in enumerate(p_list)})
    rng = random.Random(seed)
    correct = 0
    checks_total = 0
    for _ in range(n):
        doomed = c > 0.0 and rng.random() < c
        ok, checks = run_chain_general(rng, p_list, verifier_positions,
                                       q_detect, q_repair, false_positive,
                                       doomed)
        correct += ok
        checks_total += checks
    return {
        "reliability": correct / n,
        "mean_checks": checks_total / n,
        "n": n,
    }
