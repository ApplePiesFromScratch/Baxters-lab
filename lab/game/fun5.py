#!/usr/bin/env python3
"""fun5.py — where is the balance between the two pulls?

fun4 left a named mechanism: q = mean + 2 SD overprices zero-split
positions, a permanent frontier tax of 4 extra probes on identity
pairs (stop 11, optimum 7, score 88.8 vs told-7 97.7). The bonus is
curiosity priced as a constant. But a reading's information is only
worth what future rounds can spend it on: early, uncertainty is
worth paying for; late, there is no future left to buy. So the
bonus should decay with the rounds remaining, not sit constant.

SEALED BEFORE RUN (fresh seeds 19,23,29,31,37 x 600, decks the
fun2-4 runs never saw; same bars as fun2):
  variants: fixed k in {0, 0.5, 1, 1.5, 2} in q = mean + k*SD,
            and decay k_eff = 2 * (rounds remaining / 600).
  PREDICTION: decay beats fixed k=2 on score, identity stop closer
            to 7 than 11, wrong-THETA < 2%.
  BARS (for decay): wrong < 2%, beats freq by > 10, stop in [6,9].
  PLANT: wrong-THETA priced at 15 collapses decay (wrong > 20%).
  V=Q+refusal G=probe/declare path-EV TH=budget100. TIER EMPIRICAL.
  A sweep on fresh seeds is a reading, not a tuned optimum: if some
  fixed k wins, that is reported, not adopted as a claim.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from witness import Round, deal
from player import BOUNDARY_SCHEDULE, make_player

SEEDS = (19, 23, 29, 31, 37)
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


def run_fixed7(seed):
    rng = random.Random(seed)
    total = wrong = 0
    stops = []
    for pair in deal(rng, ROUNDS):
        rnd = Round(pair)
        outcome, probes, score = make_player("boundary", 7, rng)(rnd)
        total += score
        wrong += outcome == "THETA-WRONG"
        if outcome == "THETA-RIGHT":
            stops.append(probes)
    return total / ROUNDS, wrong / ROUNDS, sum(stops) / max(len(stops), 1)


def run_info(seed, k=None, decay=False, wrong_price=150):
    rng = random.Random(seed)
    reach = [0] * len(BOUNDARY_SCHEDULE)
    split = [0] * len(BOUNDARY_SCHEDULE)
    total = wrong = 0
    identity_stops = []
    for r, pair in enumerate(deal(rng, ROUNDS)):
        k_eff = 2.0 * (ROUNDS - r) / ROUNDS if decay else k
        rnd = Round(pair)
        for i, (a, b) in enumerate(BOUNDARY_SCHEDULE):
            if rnd.done or rnd.score <= 5:
                break
            q = []
            for j in range(len(BOUNDARY_SCHEDULE)):
                al, be = 1 + split[j], 1 + reach[j] - split[j]
                mean = al / (al + be)
                sd = math.sqrt(al * be / ((al + be) ** 2 * (al + be + 1)))
                q.append(min(1.0, mean + k_eff * sd))
            best, surv, ev = 0.0, 1.0, 0.0
            horizon = i + (rnd.score - 1) // 5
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


variants = [("freq", run_freq), ("told-7", run_fixed7)]
for k in (0, 0.5, 1.0, 1.5, 2.0):
    variants.append((f"k={k}", lambda s, k=k: run_info(s, k=k)))
variants.append(("decay2->0", lambda s: run_info(s, decay=True)))
variants.append(("plant15", lambda s: run_info(s, decay=True, wrong_price=15)))

results = {}
for name, fn in variants:
    rows = [fn(s) for s in SEEDS]
    results[name] = rows
    print(f"{name:10s} score {mean(rows,0):6.1f}  wrong-THETA {mean(rows,1):5.1%}  "
          f"stop/threshold {mean(rows,2):.2f}   per-seed {[round(r[0],1) for r in rows]}")

d, f, k2, plant = results["decay2->0"], results["freq"], results["k=2.0"], results["plant15"]
checks = [
    ("decay wrong-THETA < 2%", mean(d, 1) < 0.02),
    ("decay beats freq by > 10", mean(d, 0) - mean(f, 0) > 10),
    ("decay identity stop in [6,9]", 6 <= mean(d, 2) <= 9),
    ("decay beats fixed k=2 on score", mean(d, 0) > mean(k2, 0)),
    ("PLANT underpriced error collapses (wrong > 20%)", mean(plant, 1) > 0.20),
]
print()
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
print("verdict:", "PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)
