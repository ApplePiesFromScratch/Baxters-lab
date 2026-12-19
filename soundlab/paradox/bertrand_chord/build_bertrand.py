#!/usr/bin/env python3
"""Build route: analytic readings + Monte Carlo samples for Bertrand chord.
Writes samples.csv (shipped artifact) and build_output.json.
Paths resolve from this file, never from cwd."""
import csv, json, math, random
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = 1.0
N = 200000
SEEDS = {"P1": 20261219, "P2": 20261220, "P3": 20261221}

def longer(d, r=R):
    return d < r / 2.0

def gen_p1(rng, n, r=R, rot=0.0):
    # endpoints: two uniform angles; d = r*|cos(delta/2)|
    ds = []
    for _ in range(n):
        a1 = rng.uniform(0, 2 * math.pi) + rot
        a2 = rng.uniform(0, 2 * math.pi) + rot
        delta = abs(a1 - a2) % (2 * math.pi)
        ds.append(r * abs(math.cos(delta / 2.0)))
    return ds

def gen_p2(rng, n, r=R):
    return [rng.uniform(0, r) for _ in range(n)]

def gen_p3(rng, n, r=R):
    return [r * math.sqrt(rng.uniform(0, 1)) for _ in range(n)]

def main():
    exact = {"P1": Fraction(1, 3), "P2": Fraction(1, 2), "P3": Fraction(1, 4)}
    rows = []
    estimates = {}
    for proc, gen in (("P1", gen_p1), ("P2", gen_p2), ("P3", gen_p3)):
        rng = random.Random(SEEDS[proc])
        ds = gen(rng, N)
        k = sum(1 for d in ds if longer(d))
        estimates[proc] = k / N
        rows.extend((proc, f"{d:.10f}", 1 if longer(d) else 0) for d in ds)
    with open(HERE / "samples.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["procedure", "d", "longer"])
        w.writerows(rows)
    out = {
        "R": R, "N_per_procedure": N, "seeds": SEEDS,
        "exact": {k: str(v) for k, v in exact.items()},
        "exact_float": {k: float(v) for k, v in exact.items()},
        "estimates_build": estimates,
        "rows_written": len(rows),
    }
    (HERE / "build_output.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
