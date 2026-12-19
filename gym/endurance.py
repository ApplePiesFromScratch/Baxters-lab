#!/usr/bin/env python3
"""endurance.py — sustained exactness over many latches.

V: settle iteration on a conductance net (grow-style), potentials
mouthed to a 1/GRAIN grid each latch. G: latch loop. θ: residual
(max |inflow-outflow| at free places) must stay at one grain.
Metric: residual and output drift vs latches, per grain. Long runs
are where sub-grain leaks accumulate (GRID-SWALLOW family).
Plant: mouthing to a coarser grid must show larger drift.
"""
from fractions import Fraction

EDGES = [(0, 2), (1, 2), (2, 3), (1, 3), (3, 4), (2, 4), (4, 5), (3, 5)]
G = [16] * len(EDGES)
CLAMP = {0: Fraction(0), 1: Fraction(10)}
FREE = [2, 3, 4, 5]

def mouth(v, grain):
    return Fraction(round(v * grain), grain)

def settle(latches, grain):
    pot = [Fraction(0)] * 6
    for i, v in CLAMP.items():
        pot[i] = v
    for _ in range(latches):
        new = pot[:]
        for i in FREE:
            num = Fraction(0); den = 0
            for (a, b), g in zip(EDGES, G):
                if a == i:
                    num += g * pot[b]; den += g
                elif b == i:
                    num += g * pot[a]; den += g
            new[i] = mouth(num / den, grain)
        pot = new
    # residual at free places
    res = Fraction(0)
    for i in FREE:
        flow = Fraction(0)
        for (a, b), g in zip(EDGES, G):
            if a == i:
                flow += g * (pot[b] - pot[i])
            elif b == i:
                flow += g * (pot[a] - pot[i])
        res = max(res, abs(flow))
    return pot[5], res

if __name__ == "__main__":
    for grain in [1024, 64, 8]:
        for latches in [50, 500, 5000]:
            out, res = settle(latches, grain)
            print(f"grain 1/{grain} latches {latches}: output {float(out):.4f} residual {float(res):.4f}")
    o_fine, _ = settle(500, 1024)
    o_coarse, _ = settle(500, 8)
    print("plant (coarse grain drifts more):", abs(o_coarse - Fraction(941, 128)) > abs(o_fine - Fraction(941, 128)))
