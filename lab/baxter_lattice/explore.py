"""Frontier exploration per sealed selection rule. Computes density + rho
(Gaussian coupling) for SC/BCC/FCC/HCP and the Baxter family grid."""
import json, math
from fractions import Fraction
from lattice import (family_sites_d2, family_density, h_touch2,
                     classical_shells, CLASSICAL_DENSITY, rho_float_from_shells)

D2CUT = Fraction(36)

def classical_point(name):
    if name == "HCP":
        u, h2 = Fraction(1, 6), Fraction(2, 3)
        shells = family_sites_d2(u, h2, "ABAB", D2CUT, box=10)
        dens = family_density(h2)
    else:
        shells = classical_shells(name, D2CUT, box=10)
        dens = CLASSICAL_DENSITY[name]
    rho = rho_float_from_shells(shells)
    kiss = shells[Fraction(1)][0]
    return {"name": name, "density": dens, "rho": rho, "kissing": kiss,
            "ratio": dens / rho}

def family_point(u, h2, stacking):
    shells = family_sites_d2(u, h2, stacking, D2CUT, box=10)
    dmin2 = min(shells.keys())
    dens = family_density(h2)
    rho = rho_float_from_shells(shells)
    kiss = shells[Fraction(1)][0] if Fraction(1) in shells else 0
    return {"u": str(u), "h2": str(h2), "stacking": stacking,
            "density": dens, "rho": rho, "kissing": kiss,
            "dmin2": str(dmin2), "ratio": dens / rho}

def main():
    classical = [classical_point(n) for n in ("SC", "BCC", "FCC", "HCP")]
    for c in classical:
        print(f"{c['name']:4s} density={c['density']:.6f} rho={c['rho']:.6f} "
              f"kiss={c['kissing']} ratio={c['ratio']:.6f}")
    print()
    grid = []
    for k in range(0, 5):  # u = k/24, k=4 -> 1/6 excluded by rule (k<=3 candidacy; compute all, flag)
        u = Fraction(k, 24)
        ht = h_touch2(u)
        for m in range(0, 31):
            h2 = ht + Fraction(m, 60)
            for stacking in ("ABAB", "ABC"):
                p = family_point(u, h2, stacking)
                p["k"] = k; p["m"] = m
                # Pareto vs classical
                dom = [c["name"] for c in classical
                       if p["density"] >= c["density"] and p["rho"] <= c["rho"]
                       and (p["density"] > c["density"] or p["rho"] < c["rho"])]
                p["dominates"] = dom
                p["candidate"] = (k <= 3)
                grid.append(p)
    cand = [p for p in grid if p["candidate"]]
    dom_cand = [p for p in cand if p["dominates"]]
    print(f"grid points: {len(grid)}, candidates (u<1/6): {len(cand)}, "
          f"Pareto-dominating a classical: {len(dom_cand)}")
    pool = dom_cand if dom_cand else cand
    pool_sorted = sorted(pool, key=lambda p: -p["ratio"])
    print("\nTop 12 by density/rho in selection pool:")
    for p in pool_sorted[:12]:
        print(f"u={p['u']:>5s} h2={p['h2']:>7s} {p['stacking']:4s} "
              f"dens={p['density']:.6f} rho={p['rho']:.6f} kiss={p['kissing']} "
              f"ratio={p['ratio']:.6f} dominates={p['dominates']}")
    print("\nBest ratio overall (incl. u=1/6, for reference):")
    for p in sorted(grid, key=lambda p: -p["ratio"])[:5]:
        print(f"u={p['u']:>5s} h2={p['h2']:>7s} {p['stacking']:4s} "
              f"dens={p['density']:.6f} rho={p['rho']:.6f} kiss={p['kissing']} "
              f"ratio={p['ratio']:.6f} dominates={p['dominates']}")
    print("\nMax density candidate points:")
    for p in sorted(cand, key=lambda p: -p["density"])[:5]:
        print(f"u={p['u']:>5s} h2={p['h2']:>7s} {p['stacking']:4s} "
              f"dens={p['density']:.6f} rho={p['rho']:.6f} kiss={p['kissing']} "
              f"ratio={p['ratio']:.6f} dominates={p['dominates']}")
    chosen = pool_sorted[0]
    # tie-break: smaller denominator then ABAB — check near-ties within 1e-12
    near = [p for p in pool if abs(p["ratio"] - chosen["ratio"]) < 1e-12]
    if len(near) > 1:
        def denom_key(p):
            from fractions import Fraction as F
            return (F(p["u"]).denominator + F(p["h2"]).denominator,
                    0 if p["stacking"] == "ABAB" else 1)
        chosen = sorted(near, key=denom_key)[0]
    print(f"\nCHOSEN by sealed rule: u={chosen['u']} h2={chosen['h2']} "
          f"{chosen['stacking']} dens={chosen['density']:.6f} "
          f"rho={chosen['rho']:.6f} kiss={chosen['kissing']} "
          f"ratio={chosen['ratio']:.6f} dominates={chosen['dominates']}")
    with open("explore_results.json", "w") as f:
        json.dump({"classical": classical, "grid": grid, "chosen": chosen}, f, indent=1)

if __name__ == "__main__":
    main()
