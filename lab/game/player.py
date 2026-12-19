#!/usr/bin/env python3
"""player.py — strategies for THE WITNESS GAME. The player never sees
the pair; it only sees probe results. Three strategies, to find out
where the fun is:

  random    — probes uniform random small rationals. The null player.
  integers  — probes small integers only, like a human testing by hand.
  boundary  — probes the places conflations live: 0, 1, fractions
              between 0 and 1, negatives, large values, half-integers,
              refusals (b=0). This is the rigor as a probe schedule.

Each strategy takes a stopping threshold: declare THETA after that
many agreeing probes. The threshold is the strategic knob — too small
and splittable pairs burn you, too large and identity pairs bleed you.
"""
import random
from fractions import Fraction as F

BOUNDARY_SCHEDULE = [
    (0, 0), (1, 1), (F(1, 2), F(1, 2)), (2, 5), (1, 0), (0, 1),
    (-1, -1), (F(1, 10), F(1, 10)), (200, 100), (3, 2), (2, 3),
    (F(-1, 2), F(1, 2)), (5, 5), (10, 10), (F(3, 2), F(3, 2)),
    (-2, 3), (F(1, 3), F(2, 3)), (7, 7), (100, 1), (F(-3, 2), 0),
    (4, 4), (F(5, 2), F(5, 2)), (6, 6), (F(1, 4), F(3, 4)),
]

def make_player(kind, threshold, rng):
    """Returns play(round) -> (outcome, probes, score)."""
    if kind == "boundary":
        schedule = list(BOUNDARY_SCHEDULE)
    elif kind == "integers":
        schedule = [(a, b) for a in range(0, 7) for b in range(0, 7)]
    elif kind == "random":
        schedule = None
    else:
        raise ValueError(kind)

    def play(rnd):
        i = 0
        while not rnd.done:
            if rnd.probes >= threshold:
                rnd.declare_theta()
                break
            if kind == "random":
                a = F(rng.randint(-8, 8), rng.choice([1, 1, 2, 4]))
                b = F(rng.randint(-8, 8), rng.choice([1, 1, 2, 4]))
            else:
                if i >= len(schedule):
                    rnd.declare_theta()
                    break
                a, b = schedule[i]
                i += 1
            rnd.probe(a, b)
        return rnd.outcome, rnd.probes, rnd.score

    return play
