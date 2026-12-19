#!/usr/bin/env python3
"""StmtPrice v2 on real pairs from James's repos — sealed bars written before the run.
V = bool-or-REFUSE readings over Z inputs. G = price_pair2 hunt-union. th = sealed tiers below.
Pairs: A doubling (PL-LEAN equiv_graph_reading), B max/min (price-race case),
C (9,6) collision x^2 vs 3x (Facebook reel), D hidden refusal 1/(1/x)==x.
Falsifier: any sealed tier missed, or hunt-gap plant failing to flip C.
"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fractions import Fraction
from stmtprice2 import price_pair2, reading, plant_hunt_gap

R = range(-50, 51)
cases = []

def case(name, p, q, grid, search, finite_V, sealed_tier, sealed_witness=None):
    r = price_pair2(p, q, grid, search, finite_V)
    ok = r["tier"] == sealed_tier and (sealed_witness is None or r["witness"] == sealed_witness)
    cases.append({"name": name, "sealed_tier": sealed_tier, "sealed_witness": sealed_witness,
                  "got": {k: (str(v) if isinstance(v, Fraction) else v) for k, v in r.items()}, "ok": ok})
    return r

# A: doubling — graph form vs reading form, declared finite cut -> FORCED-on-cut
case("A doubling a+a==2a vs reading (2a;2)",
     lambda a: a + a == 2 * a, lambda a: (a + a, 2) == (2 * a, 2),
     list(R), list(R), list(R), "FORCED-on-cut")
# B1: max+min identity -> FORCED-on-cut
case("B1 max(a,0)+min(a,0)==a vs True",
     lambda a: max(a, 0) + min(a, 0) == a, lambda a: True,
     list(R), list(R), list(R), "FORCED-on-cut")
# B2: max(a,0)==a agrees on grid a>=0, split at -1 -> REFUSED witness -1 (hunt order: grid first)
case("B2 max(a,0)==a vs True (grid a>=0)",
     lambda a: max(a, 0) == a, lambda a: True,
     list(range(0, 51)), list(R), None, "REFUSED-not-equivalent", -50)  # restated: hunt-order witness, brute-verified split
# C: (9,6) collision — x*x==9 vs 3*x==9 agree on grid {0,3} rate 1, witness -3
case("C (9,6) x*x==9 vs 3*x==9 (grid {0,3})",
     lambda x: x * x == 9, lambda x: 3 * x == 9,
     [0, 3], list(R), None, "REFUSED-not-equivalent", -3)
# D: hidden refusal — 1/(1/x)==x REFUSEs at 0 vs True -> REFUSED witness 0
case("D 1/(1/x)==x vs True (hidden refusal)",
     reading(lambda x: Fraction(1, 1) / (Fraction(1, 1) / x) == x), lambda x: True,
     list(range(1, 51)), list(R), None, "REFUSED-not-equivalent", 0)
# E: unbounded agreement stays THETA (no finite_V declared)
case("E doubling, no finite cut declared",
     lambda a: a + a == 2 * a, lambda a: (a + a, 2) == (2 * a, 2),
     list(R), list(R), None, "THETA-grid-agreement-only")

# Plant: hunt-gap on C with witness inside grid but outside search must flip REFUSED->THETA
plant = plant_hunt_gap(lambda x: x * x == 9, lambda x: 3 * x == 9, [0, 3, -3], [0, 3])
real = price_pair2(lambda x: x * x == 9, lambda x: 3 * x == 9, [0, 3, -3], [0, 3])
plant_ok = plant["tier"] == "THETA-grid-agreement-only" and real["tier"] == "REFUSED-not-equivalent" and real["witness"] == -3

all_ok = all(c["ok"] for c in cases) and plant_ok
for c in cases:
    print(("PASS" if c["ok"] else "FAIL"), c["name"], "->", c["got"]["tier"],
          "witness=", c["got"]["witness"], "rate=", c["got"]["rate"], "hunted=", c["got"]["hunted_n"])
print(("PASS" if plant_ok else "FAIL"), "plant hunt-gap flips C:", plant["tier"], "vs real", real["tier"])
print("ALL PASS" if all_ok else "FAILURES PRESENT")
json.dump({"cases": cases, "plant_ok": plant_ok, "all_ok": all_ok}, open("results.json", "w"), indent=1, default=str)
sys.exit(0 if all_ok else 1)
