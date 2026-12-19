#!/usr/bin/env python3
"""play.py — play THE WITNESS GAME and find where the fun is.

Tournament: three strategies x stopping thresholds, 200 decks of 18
rounds each. Then one narrated deck, boundary strategy, so the
interesting rounds are visible. Then the fun curve: mean score vs
stopping threshold, drawn with the graphics engine.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "graphics"))
from fractions import Fraction as F
from witness import Round, deal
from player import make_player

def tournament(kind, threshold, decks=200, rounds=18, seed=1):
    total, witnesses, theta_right, theta_wrong, broke = 0, 0, 0, 0, 0
    probes_to_witness = []
    for d in range(decks):
        rng = random.Random(seed * 100000 + d)
        play = make_player(kind, threshold, rng)
        for pair in deal(rng, rounds):
            outcome, probes, score = play(Round(pair))
            total += score
            if outcome == "WITNESS":
                witnesses += 1
                probes_to_witness.append(probes)
            elif outcome == "THETA-RIGHT":
                theta_right += 1
            elif outcome == "THETA-WRONG":
                theta_wrong += 1
            else:
                broke += 1
    n = decks * rounds
    return {
        "mean_score": total / n,
        "witness": witnesses / n, "theta_right": theta_right / n,
        "theta_wrong": theta_wrong / n, "broke": broke / n,
        "mean_probes_to_witness": (sum(probes_to_witness) / len(probes_to_witness)
                                   if probes_to_witness else None),
    }

print("=== TOURNAMENT: mean score per round (200 decks x 18 rounds) ===")
for kind in ("random", "integers", "boundary"):
    row = []
    for th in (2, 4, 6, 8, 10, 12, 16, 24):
        r = tournament(kind, th)
        row.append(f"th{th}:{r['mean_score']:.0f}")
    print(f"  {kind:9s} " + "  ".join(row))

print()
print("=== DETAIL at each strategy's best threshold ===")
best = {}
for kind in ("random", "integers", "boundary"):
    results = {th: tournament(kind, th) for th in range(1, 25)}
    th = max(results, key=lambda t: results[t]["mean_score"])
    best[kind] = (th, results[th])
    r = results[th]
    print(f"  {kind:9s} best th={th:2d}  score {r['mean_score']:.1f}  "
          f"witness {r['witness']:.0%}  THETA-right {r['theta_right']:.0%}  "
          f"THETA-wrong {r['theta_wrong']:.0%}  broke {r['broke']:.0%}  "
          f"probes/witness {r['mean_probes_to_witness']:.1f}")

print()
print("=== ONE NARRATED DECK (boundary, th=10) — what the game feels like ===")
rng = random.Random(42)
play = make_player("boundary", 10, rng)
for pair in deal(rng, 18):
    rnd = Round(pair)
    outcome, probes, score = play(rnd)
    print(f"  {pair[0]:32s} splittable={str(pair[3]):5s} -> {outcome:11s} "
          f"probes {probes:2d} score {score:4d}")

# The fun curve: mean score vs stopping threshold, boundary strategy.
from engine import Raster, UNIT
os.makedirs("shots", exist_ok=True)
W, H = 560, 320
r = Raster(W, H)
scores = {th: tournament("boundary", th, decks=100)["mean_score"] for th in range(1, 25)}
lo, hi = min(scores.values()), max(scores.values())
def px(th, s):
    x = 50 + (th - 1) * (W - 90) / 23
    y = H - 50 - (s - lo) / max(hi - lo, 1) * (H - 100)
    return int(x), int(y)
pts = [px(th, scores[th]) for th in range(1, 25)]
for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
    r.line(x0 * UNIT, y0 * UNIT, x1 * UNIT, y1 * UNIT, (80, 200, 120))
for x, y in pts:
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            r.put((x + dx) * UNIT, (y + dy) * UNIT, (255, 200, 60))
best_th = max(scores, key=scores.get)
print()
print(f"fun curve: boundary score peaks at threshold {best_th} "
      f"(mean {scores[best_th]:.1f}), trough {lo:.1f}")
r.save("shots/fun_curve.png")
print("saved shots/fun_curve.png, books:", r.books)
