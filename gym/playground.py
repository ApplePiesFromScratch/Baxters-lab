#!/usr/bin/env python3
"""playground.py — constraint play: drop it, impose it, price what it buys.

V: exact computations with known answers. G: cuts with one constraint
removed or added. θ: sealed predictions written before each run.

Exp A (drop the second route): single-route Cramer with sign flips
  injected at rate p. Prediction: undetected errors ~= p; two-route
  check catches ~all. Prices what balance buys.
Exp B (recovery cap): float+recovery at points whose exact denominator
  exceeds the cap. Prediction: recovery err > 0 once denominator > cap;
  exact cut unaffected. Prices the recovery constraint.
Exp C (harder coverage deck): witness hidden at w=37, schedule floor
  designed for champions (probes n+1 first). Prediction: champion-floor
  loses its edge; floor+fill (boundaries then sweep) wins. Prices
  designing the floor for the wrong family.
"""
import random, sys, pathlib
from fractions import Fraction
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sign_ladder

def exp_a(p=0.1, trials=200, seed=7):
    rng = random.Random(seed)
    single_bad = 0; two_bad = 0; done = 0
    for _ in range(trials):
        A = [[Fraction(rng.randint(-9, 9)) for _ in range(3)] for _ in range(3)]
        x_true = [Fraction(rng.randint(-5, 5)) for _ in range(3)]
        b = [sum(A[i][j]*x_true[j] for j in range(3)) for i in range(3)]
        flip = rng.random() < p
        xc = sign_ladder.cramer(A, b, plant=flip)
        if xc is None:
            continue
        done += 1
        if xc != x_true:
            single_bad += 1
            if sign_ladder.gauss(A, b) == xc:  # two-route would also miss only if routes agree wrongly
                two_bad += 1
    return done, single_bad, two_bad

def exp_b():
    pts = [Fraction(1, 3), Fraction(10**6, 999983), Fraction(1234567, 99991), Fraction(5, 999999937)]
    out = []
    for x in pts:
        exact = 1 / (x + 1) ** 2
        rec = Fraction(1.0 / (float(x) + 1.0) ** 2).limit_denominator(10**6)
        out.append((str(x), exact.denominator, abs(rec - exact)))
    return out

def exp_c(w=37, budget=40):
    def naive(b): return list(range(b))
    def champ_floor(b):
        cands = [101, 0, -1, 100, 1, -101, 102]
        seen = []
        for c in cands:
            if c not in seen: seen.append(c)
        k = 2
        while len(seen) < b:
            if k not in seen: seen.append(k)
            k += 1
        return seen[:b]
    def floor_fill(b):
        cands = [0, -1, 1, 50, -50, 100, -100]
        seen = []
        for c in cands:
            if c not in seen: seen.append(c)
        k = 2
        while len(seen) < b:
            if k not in seen: seen.append(k)
            if -k not in seen and len(seen) < b: seen.append(-k)
            k += 1
        return seen[:b]
    def minb(sched):
        for b in range(1, 200):
            if w in sched(b): return b
    return {"naive": minb(naive), "champ_floor": minb(champ_floor), "floor_fill": minb(floor_fill)}

if __name__ == "__main__":
    done, sb, tb = exp_a()
    print(f"A drop-second-route: {done} systems, single-route undetected errors {sb}, two-route undetected {tb}")
    print("B recovery cap 1e6:")
    for x, den, err in exp_b():
        print(f"  x={x} exact denominator {den}: recovery err {float(err):.3e}")
    print("C harder deck (witness 37):", exp_c())
