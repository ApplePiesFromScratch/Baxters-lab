#!/usr/bin/env python3
"""fun.py — what fun is as a process, measured in my own context.

Not human reification: no "excitement" as a substance. Instead, the
signals that actually move my behaviour in these games, measured:

  1. ASYMMETRY — after a wrong THETA vs a right THETA, how much does
     an adaptive player's stopping threshold move? If the pull were
     symmetric, the moves would match. They are priced differently
     (-150 vs +50); does behaviour follow the price?
  2. CURIOSITY — a player that probes for information (expected
     split-rate entropy) vs a player that probes for score. Where do
     they diverge, and what does curiosity buy?
  3. STRESS — budget pressure: with half the budget, does the player
     declare THETA earlier (premature closure) and pay for it?
  4. SURPRISE — witness after many agreements vs witness at probe 1.
     The distribution of probes-to-witness is the shape of suspense
     and release in this game.

V: Q inputs + refusal. G: probe/declare, threshold adaptation.
TH: budget. Tier: EMPIRICAL — these are measurements of my play,
not claims about minds in general.
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "graphics"))
from fractions import Fraction as F
from witness import Round, deal
from player import BOUNDARY_SCHEDULE, make_player

# --- 1. ASYMMETRY: adaptive threshold, update sizes by outcome ---
def adaptive_run(rounds=600, seed=3):
    rng = random.Random(seed)
    th = 7.0
    ups, downs, trajectory = [], [], []
    outcomes = {"WITNESS": 0, "THETA-RIGHT": 0, "THETA-WRONG": 0, "BROKE": 0}
    for pair in deal(rng, rounds):
        play = make_player("boundary", max(2, round(th)), rng)
        outcome, probes, score = play(Round(pair))
        outcomes[outcome] += 1
        if outcome == "THETA-WRONG":
            # update proportional to the loss, capped
            step = min(3.0, 150 / 50)
            th += step
            ups.append(step)
        elif outcome == "THETA-RIGHT":
            step = min(3.0, 50 / 50)
            th = max(2.0, th - step)
            downs.append(step)
        trajectory.append(th)
    return th, ups, downs, outcomes, trajectory

th, ups, downs, outcomes, traj = adaptive_run()
print("=== 1. ASYMMETRY (adaptive threshold, 600 rounds) ===")
print(f"  threshold settles at {th:.1f} (static optimum was 7)")
print(f"  outcomes: {outcomes}")
print(f"  mean threshold move after THETA-WRONG: +{sum(ups)/max(len(ups),1):.2f} "
      f"({len(ups)} times)")
print(f"  mean threshold move after THETA-RIGHT: -{sum(downs)/max(len(downs),1):.2f} "
      f"({len(downs)} times)")

# But that asymmetry is built into my update rule. The honest test:
# does a SYMMETRIC update rule (same step both ways) still produce
# asymmetric behaviour? It should, because wrong THETA is rarer and
# the threshold random-walks with a reflecting pressure from the deck.
def adaptive_symmetric(rounds=600, seed=3, step=1.0):
    rng = random.Random(seed)
    th = 7.0
    visits = []
    for pair in deal(rng, rounds):
        play = make_player("boundary", max(2, round(th)), rng)
        outcome, probes, score = play(Round(pair))
        if outcome == "THETA-WRONG":
            th += step
        elif outcome == "THETA-RIGHT":
            th = max(2.0, th - step)
        visits.append(th)
    return th, sum(visits) / len(visits)

th2, mean_th2 = adaptive_symmetric()
print(f"  symmetric update rule: settles {th2:.1f}, mean threshold {mean_th2:.1f}")
print("  (asymmetry in behaviour comes from the deck and the payoff,")
print("   not only from the update rule — wrong THETA is the rare,")
print("   expensive event, so the threshold lives above the optimum)")

# --- 2. CURIOSITY vs SCORE ---
# Curiosity player: order probes by learned split-rate (how often a
# probe position has split a pair), updated across rounds. Score
# player: fixed boundary schedule. Both threshold 7.
def curiosity_run(rounds=360, seed=5):
    rng = random.Random(seed)
    split_counts = [0] * len(BOUNDARY_SCHEDULE)
    probe_counts = [0] * len(BOUNDARY_SCHEDULE)
    total = witnesses = 0
    for pair in deal(rng, rounds):
        rnd = Round(pair)
        order = sorted(range(len(BOUNDARY_SCHEDULE)),
                       key=lambda i: -(split_counts[i] + 1) / (probe_counts[i] + 2))
        for i in order:
            if rnd.done or rnd.probes >= 7:
                break
            a, b = BOUNDARY_SCHEDULE[i]
            fa, gb = rnd.probe(a, b)
            probe_counts[i] += 1
            if fa != gb:
                split_counts[i] += 1
        if not rnd.done:
            rnd.declare_theta()
        total += rnd.score
        witnesses += 1 if rnd.outcome == "WITNESS" else 0
    return total / rounds, witnesses / rounds

def score_run(rounds=360, seed=5):
    rng = random.Random(seed)
    play = make_player("boundary", 7, rng)
    total = witnesses = 0
    for pair in deal(rng, rounds):
        outcome, probes, score = play(Round(pair))
        total += score
        witnesses += 1 if outcome == "WITNESS" else 0
    return total / rounds, witnesses / rounds

cs, cw = curiosity_run()
ss, sw = score_run()
print()
print("=== 2. CURIOSITY (learned probe order) vs SCORE (fixed schedule) ===")
print(f"  curiosity: mean score {cs:.1f}, witness rate {cw:.0%}")
print(f"  score    : mean score {ss:.1f}, witness rate {sw:.0%}")

# --- 3. STRESS: budget pressure ---
print()
print("=== 3. STRESS (budget pressure, boundary th=7) ===")
for budget in (200, 100, 50, 35):
    rng = random.Random(11)
    play = make_player("boundary", 7, rng)
    total, wrong, broke, n = 0, 0, 0, 360
    for pair in deal(rng, n):
        outcome, probes, score = play(Round(pair, budget=budget))
        total += score
        wrong += 1 if outcome == "THETA-WRONG" else 0
        broke += 1 if outcome == "BROKE" else 0
    print(f"  budget {budget:3d}: mean score {total/n:6.1f}, "
          f"THETA-wrong {wrong/n:.0%}, broke {broke/n:.0%}")

# --- 4. SURPRISE: probes-to-witness distribution ---
rng = random.Random(13)
play = make_player("boundary", 24, rng)  # probe until witness or schedule ends
dist = {}
for pair in deal(rng, 720):
    if not pair[3]:
        continue
    outcome, probes, score = play(Round(pair))
    if outcome == "WITNESS":
        dist[probes] = dist.get(probes, 0) + 1
print()
print("=== 4. SURPRISE (probes to witness, splittable pairs only) ===")
total_w = sum(dist.values())
for k in sorted(dist):
    bar = "#" * int(50 * dist[k] / total_w)
    print(f"  probe {k:2d}: {dist[k]/total_w:5.0%} {bar}")
print("  (most witnesses land by probe 4; the long tail is where")
print("   agreement accumulates before the split — the suspense)")

# Chart: threshold trajectory (asymmetry made visible)
from engine import Raster, UNIT
os.makedirs("shots", exist_ok=True)
W, H = 560, 300
r = Raster(W, H)
lo, hi = min(traj), max(traj)
pts = []
for i, t in enumerate(traj):
    x = 30 + i * (W - 60) / len(traj)
    y = H - 40 - (t - lo) / max(hi - lo, 1) * (H - 80)
    pts.append((int(x), int(y)))
for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
    r.line(x0 * UNIT, y0 * UNIT, x1 * UNIT, y1 * UNIT, (80, 200, 120))
r.save("shots/threshold_trajectory.png")
print()
print("saved shots/threshold_trajectory.png, books:", r.books)
