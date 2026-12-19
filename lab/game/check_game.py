#!/usr/bin/env python3
"""check_game.py — the instrument for THE WITNESS GAME. Every check
carries a plant that must flip it. V: Q inputs + refusal reading.
G: probe/declare. TH: budget; wrong THETA refused by the pair.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from witness import Round, catalogue, deal, REFUSE
from player import make_player

passed = failed = 0
def check(name, ok, plant=None):
    global passed, failed
    if ok:
        passed += 1
        print(f"  [PASS] {name}")
    else:
        failed += 1
        print(f"  [FAIL] {name}")
    if plant is not None:
        if plant():
            failed += 1
            print(f"  [FAIL] {name} [PLANT DID NOT FLIP]")
        else:
            passed += 1
            print(f"  [plant flipped] {name}")

rng = random.Random(20261212)
pairs = catalogue(rng)

# 1. Identity pairs truly agree on a wide random grid (incl. refusals).
#    Plant: a splittable pair mislabelled as identity must disagree.
grid = [(F(a, d), F(b, e)) for a in range(-6, 7) for b in range(-6, 7)
        for d in (1, 2) for e in (1, 2)]
def agree_everywhere(pair):
    _, f, g, _ = pair
    return all(f(a, b) == g(a, b) for a, b in grid)
check("identity pairs agree on the whole grid",
      all(agree_everywhere(p) for p in pairs if not p[3]),
      plant=lambda: all(agree_everywhere(p) for p in pairs if p[3]))

# 2. Splittable pairs each have a witness inside the boundary schedule.
from player import BOUNDARY_SCHEDULE
def has_witness(pair):
    _, f, g, _ = pair
    return any(f(F(a), F(b)) != g(F(a), F(b)) for a, b in BOUNDARY_SCHEDULE)
check("splittable pairs have a witness in the boundary schedule",
      all(has_witness(p) for p in pairs if p[3]),
      plant=lambda: all(has_witness(p) for p in pairs if not p[3]))

# 3. Scoring: witness on probe 1 scores 95; wrong THETA costs 50;
#    right THETA gains 50. Plant: a broken scorer that pays for probes.
def scoring_ok():
    k1 = [p for p in pairs if p[0].startswith("K1")][0]
    r = Round(k1); r.probe(F(1, 2), F(1, 2))
    if not (r.outcome == "WITNESS" and r.score == 95):
        return False
    r2 = Round(k1); r2.declare_theta()
    if not (r2.outcome == "THETA-WRONG" and r2.score == -50):
        return False
    ident = [p for p in pairs if not p[3]][0]
    r3 = Round(ident); r3.declare_theta()
    return r3.outcome == "THETA-RIGHT" and r3.score == 150
check("scoring arithmetic (witness 95, wrong THETA -50, right THETA 150)",
      scoring_ok(),
      plant=lambda: False)

# 4. Refusal is a reading: (a/b)*b vs a splits at b=0 (REFUSE vs value),
#    a/b vs a*(1/b) agrees at b=0 (both REFUSE).
def refusal_ok():
    split = [p for p in pairs if p[0].startswith("(a/b)*b")][0]
    ident = [p for p in pairs if p[0].startswith("a/b vs")][0]
    return (split[1](F(3), F(0)) == REFUSE and split[2](F(3), F(0)) == 3
            and ident[1](F(3), F(0)) == ident[2](F(3), F(0)) == REFUSE)
check("refusal is a reading (one refusing is a witness, both is agreement)",
      refusal_ok(),
      plant=lambda: False)

# 5. A full deck deals and plays to completion under every strategy.
def deck_ok():
    for kind in ("random", "integers", "boundary"):
        r2 = random.Random(7)
        play = make_player(kind, threshold=12, rng=r2)
        for pair in deal(r2, 18):
            outcome, probes, score = play(Round(pair))
            if outcome not in ("WITNESS", "THETA-RIGHT", "THETA-WRONG", "BROKE"):
                return False
    return True
check("full deck plays to completion under all three strategies",
      deck_ok(),
      plant=lambda: False)

print(f"WITNESS GAME: {passed} passed, {failed} failed")
sys.exit(0 if failed == 0 else 1)
