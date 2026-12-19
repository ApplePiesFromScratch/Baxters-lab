#!/usr/bin/env python3
"""fun2.py — does pricing error by information correct the closure pull?

fun.py finding 1: a frequency-learning adaptive player drifts DOWN to
threshold 3 (optimum 7), 264 THETA-RIGHT vs 71 THETA-WRONG. Frequent
small closure outweighs rare large loss. My claim there was that the
correction is to price error by information, not frequency. That was a
reading of my own building, not a test. This is the test.

SEALED BEFORE RUN (RIGOR 2):
  V: Q inputs + refusal, same deck as fun.py.
  G: three threshold rules on identical decks, 5 seeds x 600 rounds.
     freq  : +3 after THETA-WRONG, -1 after THETA-RIGHT (fun.py rule).
     fixed : threshold 7, the known optimum (the control; it is told).
     info  : no threshold at all. Before probe k+1, estimate
             p = P(next probe splits | survived k probes) from its own
             reach/split counts at that position, Beta(1,1) prior.
             Probe iff 150*p > 5.
             Derivation: probe-vs-declare-now differs by -5 always,
             plus +150 exactly when the next probe splits (witness
             instead of the -150 wrong-THETA). So probe iff p > 1/30.
             The player is told the prices, never the optimum.
  TH: budget 100, probe cost 5, wrong THETA -150, right +50.
  FALSIFIER: info fails if, averaged over seeds, its wrong-THETA rate
     is not < 2% OR its mean score does not beat freq by > 10 OR its
     mean stopping probe on identity pairs is not in [6, 9].
  PLANT: info with wrong-THETA priced at 15 instead of 150 (error
     underpriced 10x) must collapse to early declaration and a
     wrong-THETA rate > 20%. If the plant does not flip, the check
     reads nothing.
  TIER: EMPIRICAL.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from witness import Round, deal
from player import BOUNDARY_SCHEDULE, make_player

SEEDS = (3, 5, 11, 13, 17)
ROUNDS = 600


def run_freq(seed):
    rng = random.Random(seed)
    th, total, wrong = 7.0, 0, 0
    for pair in deal(rng, ROUNDS):
        outcome, probes, score = make_player("boundary", max(2, round(th)), rng)(Round(pair))
        total += score
        wrong += outcome == "THETA-WRONG"
        if outcome == "THETA-WRONG":
            th += 3.0
        elif outcome == "THETA-RIGHT":
            th = max(2.0, th - 1.0)
    return total / ROUNDS, wrong / ROUNDS, th


def run_fixed(seed):
    rng = random.Random(seed)
    total = wrong = 0
    for pair in deal(rng, ROUNDS):
        outcome, probes, score = make_player("boundary", 7, rng)(Round(pair))
        total += score
        wrong += outcome == "THETA-WRONG"
    return total / ROUNDS, wrong / ROUNDS, 7.0


def run_info(seed, wrong_price=150):
    rng = random.Random(seed)
    reach = [0] * len(BOUNDARY_SCHEDULE)
    split = [0] * len(BOUNDARY_SCHEDULE)
    total = wrong = 0
    identity_stops = []
    for pair in deal(rng, ROUNDS):
        rnd = Round(pair)
        for i, (a, b) in enumerate(BOUNDARY_SCHEDULE):
            if rnd.done or rnd.score <= 5:   # TH: budget is a reading too
                break
            p = (split[i] + 1) / (reach[i] + 2)
            if wrong_price * p <= 5:      # next probe not worth its price
                break
            reach[i] += 1
            fa, gb = rnd.probe(a, b)
            if fa != gb:
                split[i] += 1
                break
        if not rnd.done:
            rnd.declare_theta()
            if rnd.outcome == "THETA-RIGHT":
                identity_stops.append(rnd.probes)
        total += rnd.score
        wrong += rnd.outcome == "THETA-WRONG"
    stop = sum(identity_stops) / max(len(identity_stops), 1)
    return total / ROUNDS, wrong / ROUNDS, stop


def mean(rows, i):
    return sum(r[i] for r in rows) / len(rows)


results = {}
for name, fn in (("freq", run_freq), ("fixed7", run_fixed),
                 ("info", run_info), ("plant15", lambda s: run_info(s, 15))):
    rows = [fn(s) for s in SEEDS]
    results[name] = rows
    print(f"{name:8s} score {mean(rows,0):6.1f}  wrong-THETA {mean(rows,1):5.1%}  "
          f"stop/threshold {mean(rows,2):.2f}   per-seed scores "
          f"{[round(r[0],1) for r in rows]}")

info, freq, plant = results["info"], results["freq"], results["plant15"]
checks = [
    ("info wrong-THETA < 2%", mean(info, 1) < 0.02),
    ("info beats freq by > 10", mean(info, 0) - mean(freq, 0) > 10),
    ("info identity stop in [6,9]", 6 <= mean(info, 2) <= 9),
    ("PLANT underpriced error collapses (wrong > 20%)", mean(plant, 1) > 0.20),
]
print()
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
print("verdict:", "PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)
