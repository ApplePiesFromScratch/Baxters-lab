"""Check route: re-read shipped table.csv, decide sealed bars with exact Fractions."""
import csv, json, os
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "table.csv"))))
assert len(rows) == 4, f"coverage: expected 4 data rows, read {len(rows)}"
cell = {(r["treatment"], r["stratum"]): (int(r["successes"]), int(r["attempts"])) for r in rows}
rate = {k: F(a, b) for k, (a, b) in cell.items()}
def pooled(t, cells=cell):
    return F(sum(k for (tt, s), (k, n) in cells.items() if tt == t),
             sum(n for (tt, s), (k, n) in cells.items() if tt == t))
def share(t, s, cells=cell):
    return F(cells[(t, s)][1], sum(n for (tt, ss), (k, n) in cells.items() if tt == t))
P = {t: pooled(t) for t in "AB"}
B1 = rate[("B","mild")] > rate[("A","mild")] and rate[("B","severe")] > rate[("A","severe")] and P["A"] > P["B"]
ident = all(P[t] == sum(share(t, s) * rate[(t, s)] for s in ("mild", "severe")) for t in "AB")
std = {t: (rate[(t,"mild")] + rate[(t,"severe")]) / 2 for t in "AB"}
B2 = ident and std["B"] > std["A"]
# plants
eq = {("A","mild"):(80,100), ("B","mild"):(90,100), ("A","severe"):(20,100), ("B","severe"):(30,100)}
plant_a = pooled("B", eq) > pooled("A", eq)
sw = {("B" if t=="A" else "A", s): v for (t, s), v in cell.items()}
rsw = {k: F(a,b) for k,(a,b) in sw.items()}
plant_b = (rsw[("A","mild")] > rsw[("B","mild")] and rsw[("A","severe")] > rsw[("B","severe")]
           and pooled("B", sw) > pooled("A", sw))
slope = rate[("B","severe")] - rate[("B","mild")]  # derived sign: pooled B(s) slope
def pooledB(s): return (1 - s) * rate[("B","mild")] + s * rate[("B","severe")]
cross = (rate[("B","mild")] - P["A"]) / (rate[("B","mild")] - rate[("B","severe")])
sweep = [pooledB(F(i,100)) for i in range(101)]
plant_c = (slope < 0 and all(sweep[i] > sweep[i+1] for i in range(100))
           and F(0) < cross < F(1) and pooledB(F(10,100)) > P["A"] and pooledB(F(90,100)) < P["A"])
ren = {(t, "severe" if s=="mild" else "mild"): v for (t, s), v in cell.items()}
# readings unchanged: pooled same; stratum winners same rows under new names
plant_d = pooled("A", ren) == P["A"] and pooled("B", ren) == P["B"]
B3 = plant_a and plant_b and plant_c and plant_d
build = json.load(open(os.path.join(HERE, "build_output.json")))
agree = (build["B1_float"] == bool(B1)
         and abs(build["pooled"]["A"] - float(P["A"])) < 1e-12
         and abs(build["pooled"]["B"] - float(P["B"])) < 1e-12)
res = {"rows_read": len(rows),
       "rates": {f"{t}_{s}": str(rate[(t,s)]) for t in "AB" for s in ("mild","severe")},
       "pooled": {t: str(P[t]) for t in "AB"},
       "pooled_decimal": {t: float(P[t]) for t in "AB"},
       "shares": {f"{t}_{s}": str(share(t,s)) for t in "AB" for s in ("mild","severe")},
       "standardized": {t: str(std[t]) for t in "AB"},
       "crossover_B_severe_share": str(cross), "crossover_decimal": float(cross),
       "B1": bool(B1), "B2": bool(B2), "identity_exact": bool(ident),
       "plants": {"a_equalize_flips": bool(plant_a), "b_labelswap_flips": bool(plant_b),
                  "c_loadsweep_flips": bool(plant_c), "d_rename_invariant": bool(plant_d)},
       "B3": bool(B3), "B4_routes_agree": bool(agree)}
json.dump(res, open(os.path.join(HERE, "check_output.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
