"""Selection per restated seal: minimize composite RATE score over the
family grid; classical graphs as comparison readings on the same bench."""
import json, math, time
from fractions import Fraction
import numpy as np
from rate_bench import build_bravais, build_abab, bench
from lattice import h_touch2, family_density

SQ3 = math.sqrt(3.0)


def classical_build(name):
    if name == "SC":
        M = np.eye(3)
        return build_bravais(M, (8, 8, 8))
    if name == "BCC":
        s = 1 / SQ3
        M = np.array([[1, 1, -1], [1, -1, 1], [-1, 1, 1]], dtype=float) * s
        return build_bravais(M, (8, 8, 8))
    if name == "FCC":
        s = 1 / math.sqrt(2)
        M = np.array([[1, 1, 0], [1, 0, 1], [0, 1, 1]], dtype=float) * s
        return build_bravais(M, (8, 8, 8))
    if name == "HCP":
        return build_abab(1/6, math.sqrt(2/3))
    raise ValueError(name)


def family_build(u_f: Fraction, h2_f: Fraction, stacking: str):
    u = float(u_f); h = math.sqrt(float(h2_f))
    if stacking == "ABAB":
        return build_abab(u, h)
    # ABC: Bravais a3 = (1/2, sqrt3*u, h)
    M = np.array([[1.0, 0.0, 0.0], [0.5, SQ3/2, 0.0], [0.5, SQ3*u, h]])
    return build_bravais(M, (8, 8, 8))


def fmt_comp(c):
    return f"unsettled={c[0]} vents={c[1]} slabPeakD={c[2]:.4f} slabSettle={c[3]} spikeSettle={c[4]} spikePeakD={c[5]:.4f}"


def main():
    t0 = time.time()
    classical = {}
    for name in ("SC", "BCC", "FCC", "HCP"):
        F, pos, lf, M, P = classical_build(name)
        b = bench(F, M, P, lf)
        classical[name] = b
        print(f"{name:4s} k={b['k_mean']:.1f} {fmt_comp(b['composite'])} "
              f"slab={b['slab']['verdict']} spike={b['spike']['verdict']} "
              f"growth={b['growth']['verdict']}")
    print()
    grid = []
    for k in range(0, 4):
        u = Fraction(k, 24)
        ht = h_touch2(u)
        for m in range(0, 31):
            h2 = ht + Fraction(m, 60)
            for stacking in ("ABAB", "ABC"):
                F, pos, lf, M, P = family_build(u, h2, stacking)
                b = bench(F, M, P, lf)
                grid.append({"u": str(u), "h2": str(h2), "stacking": stacking,
                             "k": k, "m": m, "density": family_density(h2),
                             "k_mean": b["k_mean"], "composite": list(b["composite"]),
                             "slab_verdict": b["slab"]["verdict"],
                             "spike_verdict": b["spike"]["verdict"],
                             "growth_verdict": b["growth"]["verdict"],
                             "slab": b["slab"], "spike": b["spike"],
                             "growth": b["growth"]})
    grid_sorted = sorted(grid, key=lambda p: tuple(p["composite"]))
    print(f"grid {len(grid)} points in {time.time()-t0:.1f}s. Top 10 by composite:")
    for p in grid_sorted[:10]:
        print(f"u={p['u']:>5s} h2={p['h2']:>7s} {p['stacking']:4s} k={p['k_mean']:.1f} "
              f"dens={p['density']:.4f} {fmt_comp(p['composite'])} "
              f"slab={p['slab_verdict']} spike={p['spike_verdict']} growth={p['growth_verdict']}")
    chosen = grid_sorted[0]
    # tie-break check
    near = [p for p in grid if tuple(p["composite"]) == tuple(chosen["composite"])]
    if len(near) > 1:
        def dk(p):
            return (Fraction(p["u"]).denominator + Fraction(p["h2"]).denominator,
                    0 if p["stacking"] == "ABAB" else 1)
        chosen = sorted(near, key=dk)[0]
        print(f"tie among {len(near)} -> tie-break chose u={chosen['u']} h2={chosen['h2']} {chosen['stacking']}")
    print(f"\nCHOSEN: u={chosen['u']} h2={chosen['h2']} {chosen['stacking']} "
          f"density={chosen['density']:.6f} {fmt_comp(chosen['composite'])}")
    cc = tuple(chosen["composite"])
    for name, b in classical.items():
        beaten = cc < tuple(b["composite"])
        print(f"  vs {name}: {'BEATS' if beaten else 'does not beat'} "
              f"({fmt_comp(b['composite'])})")
    with open("select_results.json", "w") as f:
        json.dump({"classical": {n: {"composite": list(b["composite"]),
                                      "k_mean": b["k_mean"], "slab": b["slab"],
                                      "spike": b["spike"], "growth": b["growth"]}
                                 for n, b in classical.items()},
                   "grid": grid, "chosen": chosen}, f, indent=1, default=str)

if __name__ == "__main__":
    main()
