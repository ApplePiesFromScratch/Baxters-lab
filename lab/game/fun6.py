#!/usr/bin/env python3
"""fun6.py — combine the two mechanisms that each paid alone.

Finding 2: learned probe ORDER (curiosity) scored 102.1 at fixed
threshold 7 — information could reorder future probes.
fun5: info-priced STOPPING (k=0, path EV) scored 94.8 on a fixed
schedule — information could only extend stopping, a frontier tax.
Synthesis: curiosity pays where a reading can move a future action.
Test: learned order + info-priced stopping together. If the
synthesis holds, the combination should recover or beat the told
optimum (fixed schedule, threshold 7, score 97.7) without being told
the threshold — the stopping reading now has somewhere to go,
because the order it prices is itself learned.

SEALED BEFORE RUN (fresh seeds 41,43,47,53,59 x 600):
  PREDICTION: combination >= told-7 on score, wrong-THETA < 2%,
              combination >= each single-mechanism variant - 1.
  PLANT: wrong-THETA priced at 15 collapses the combination.
  V=Q+refusal G=probe/declare, learned order + path-EV stop.
  TH=budget100. TIER EMPIRICAL.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from witness import Round, deal
from player import BOUNDARY_SCHEDULE, make_player

SEEDS = (41, 43, 47, 53, 59)
ROUNDS = 600
N = len(BOUNDARY_SCHEDULE)

def q_estimates(reach, split, k=0.0):
    q = []
    for j in range(N):
        al, be = 1 + split[j], 1 + reach[j] - split[j]
        mean = al / (al + be)
        sd = math.sqrt(al * be / ((al + be) ** 2 * (al + be + 1)))
        q.append(min(1.0, mean + k * sd))
    return q

def run(seed, order_learned, info_stop, wrong_price=150):
    rng = random.Random(seed)
    reach = [0] * N
    split = [0] * N
    total = wrong = 0
    identity_stops = []
    for pair in deal(rng, ROUNDS):
        rnd = Round(pair)
        while not rnd.done:
            q = q_estimates(reach, split)
            if order_learned:
                order = sorted(range(N), key=lambda j: -q[j])
            else:
                order = list(range(N))
            remaining = [j for j in order if reach[j] == reach[j]]  # all
            # probes already used this round are excluded by tracking
            used = getattr(rnd, "_used", set())
            remaining = [j for j in order if j not in used]
            if info_stop:
                best, surv, ev = 0.0, 1.0, 0.0
                horizon = (rnd.score - 1) // 5
                for j in remaining[:horizon]:
                    ev += surv * (-5 + wrong_price * q[j])
                    surv *= 1 - q[j]
                    best = max(best, ev)
                if best <= 0:
                    break
            else:
                if rnd.probes >= 7:
                    break
            if not remaining or rnd.score <= 5:
                break
            j = remaining[0]
            used.add(j)
            rnd._used = used
            reach[j] += 1
            a, b = BOUNDARY_SCHEDULE[j]
            fa, gb = rnd.probe(a, b)
            if fa != gb:
                split[j] += 1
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

variants = [
    ("told-7 fixed", lambda s: run(s, False, False)),
    ("order+th7", lambda s: run(s, True, False)),
    ("fixed+info", lambda s: run(s, False, True)),
    ("COMBO", lambda s: run(s, True, True)),
    ("plant15", lambda s: run(s, True, True, wrong_price=15)),
]
results = {}
for name, fn in variants:
    rows = [fn(s) for s in SEEDS]
    results[name] = rows
    print(f"{name:14s} score {mean(rows,0):6.1f}  wrong-THETA {mean(rows,1):5.1%}  "
          f"identity stop {mean(rows,2):.2f}   per-seed {[round(r[0],1) for r in rows]}")

c, t, o, f, p = (results[k] for k in ("COMBO", "told-7 fixed", "order+th7", "fixed+info", "plant15"))
checks = [
    ("COMBO >= told-7 on score", mean(c, 0) >= mean(t, 0)),
    ("COMBO wrong-THETA < 2%", mean(c, 1) < 0.02),
    ("COMBO >= order+th7 - 1", mean(c, 0) >= mean(o, 0) - 1),
    ("COMBO >= fixed+info - 1", mean(c, 0) >= mean(f, 0) - 1),
    ("PLANT underpriced error collapses (wrong > 20%)", mean(p, 1) > 0.20),
]
print()
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
print("verdict:", "PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)
