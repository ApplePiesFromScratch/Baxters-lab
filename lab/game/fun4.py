#!/usr/bin/env python3
"""fun4.py — restated after fun3.py FAILED its sealed falsifier.

fun3 (uncertainty-priced q, path EV) scored 71.2, wrong-THETA 0.0%,
identity stop 19.00 = the budget guard, every seed. Mechanism, read
off the counts: positions 20-24 are never reached (budget allows 19
probes), so their q stays capped at 1.0 — a phantom certain split
beyond the horizon — and the path EV chases it on every identity
pair. The horizon is part of theta; pricing a path you cannot walk
is pricing a reading you cannot take. fun4 limits EV depth to probes
the remaining budget can actually pay for. Same rule otherwise,
same bars, sealed before this run.

fun3 was itself restated after fun2.py FAILED its sealed falsifier.

fun2 greedy info-pricing (probe iff 150*p_next > 5, p_next = posterior
mean split rate at the next position) scored 63.7, wrong-THETA 31.9%,
identity stop 2.96. FAIL, recorded, checker not edited (RIGOR 4).
Two mechanisms, read off the counts:
  1. LOCK-IN. Seed 3: probe 1 split 1 time in its first 58 reaches,
     p_est hit exactly 1/30, the rule stopped probing probe 1 forever
     and so never took another reading there. A point estimate prices
     the reading and ignores its own uncertainty; premature closure
     by another route.
  2. GATEWAY. Probes 5-6 ((1,0),(0,1)) never split anything, so a
     next-probe price stops there — and never reaches probe 7, where
     sqrt(a^2) vs a splits. The value of a probe is not only its own
     split chance; it is the path it opens. Local rate, not path sum.

RESTATED RULE (sealed before this run, same bars as fun2):
  q_i = posterior mean split rate at position i + 2 posterior SDs
        (Beta(1+s, 1+n-s); uncertainty priced, curiosity as a term).
  Before each probe, price every stopping depth D ahead:
        EV(D) = sum_{j< D} P(survive to j) * (-5 + 150*q_j)
  Probe iff max_D EV(D) > 0. Replan after every reading.
  FALSIFIER: wrong-THETA < 2%, score beats freq (86.1) by > 10,
     identity stop in [6,9], averaged over seeds 3,5,11,13,17 x 600.
  PLANT: wrong-THETA priced at 15 in the EV must collapse to early
     declaration, wrong-THETA > 20%.
  V/G/TH as fun2. TIER: EMPIRICAL.
"""
import math, os, random, sys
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


def run_info_path(seed, wrong_price=150):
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
            q = []
            for j in range(len(BOUNDARY_SCHEDULE)):
                al, be = 1 + split[j], 1 + reach[j] - split[j]
                mean = al / (al + be)
                sd = math.sqrt(al * be / ((al + be) ** 2 * (al + be + 1)))
                q.append(min(1.0, mean + 2 * sd))
            best, surv, ev = 0.0, 1.0, 0.0
            horizon = i + (rnd.score - 1) // 5  # probes budget can pay for
            for j in range(i, min(len(BOUNDARY_SCHEDULE), horizon)):
                ev += surv * (-5 + wrong_price * q[j])
                surv *= 1 - q[j]
                best = max(best, ev)
            if best <= 0:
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
for name, fn in (("freq", run_freq), ("info-path", run_info_path),
                 ("plant15", lambda s: run_info_path(s, 15))):
    rows = [fn(s) for s in SEEDS]
    results[name] = rows
    print(f"{name:10s} score {mean(rows,0):6.1f}  wrong-THETA {mean(rows,1):5.1%}  "
          f"stop/threshold {mean(rows,2):.2f}   per-seed scores "
          f"{[round(r[0],1) for r in rows]}")

info, freq, plant = results["info-path"], results["freq"], results["plant15"]
checks = [
    ("info-path wrong-THETA < 2%", mean(info, 1) < 0.02),
    ("info-path beats freq by > 10", mean(info, 0) - mean(freq, 0) > 10),
    ("info-path identity stop in [6,9]", 6 <= mean(info, 2) <= 9),
    ("PLANT underpriced error collapses (wrong > 20%)", mean(plant, 1) > 0.20),
]
print()
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
print("verdict:", "PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)
