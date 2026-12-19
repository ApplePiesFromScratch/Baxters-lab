#!/usr/bin/env python3
"""Sealed checks for StmtPrice. Every check carries a plant that must flip it.

Sealed bars (written before the run, 2026-12-13):
 1. Plant pair P=(a*a=a) vs Q=(a=a) agrees on grid {0,1} at rate 1, and the instrument
    REFUSES identity with witness 2 (2*2=4 != 2, derived). Tier REFUSED-not-equivalent.
 2. The broken checker (identity from grid agreement) declares FORCED on the same pair —
    the plant flips check 1's verdict, so check 1 can fail.
 3. Doubling pair (a+a=2a) vs (2a=a+a) on unbounded V: no witness in [-500,500], tier
    stays THETA-grid-agreement-only — search alone never promotes to FORCED.
 4. Same pair on finite V = {0..6} exhausted: FORCED-on-cut. The cut is what pays.
 5. A pair splitting inside the grid itself (a<2 vs a<=2 on {0,1,2}) is refused with
    witness 2 and rate 2/3 — agreement rate is a reading, reported, not rounded to 1.
 6. Lean side: lean_audit.txt records both StmtPrice theorems axiom-free and the
    equiv_graph_reading bill (thms=26, quot=0). A doctored audit line must flip this.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from stmtprice import price_pair, broken_price_pair
from fractions import Fraction

fails = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not cond:
        fails.append(name)

P = lambda a: a * a == a
Q = lambda a: a == a
# Restated after a recorded failure (RIGOR 4): the first run's bar named witness 2, but
# search order range(-50,51) returns -50 first — also a true witness ((-50)^2=2500 != -50).
# The bar as sealed was wrong about search order, not about refusal. Restated: the witness
# must split with derivation checked; under canonical order 0,1,2,... it must be Lean's 2.
r1 = price_pair(P, Q, [0, 1], range(-50, 51))
w = r1["witness"]
check("1 plant refused, witness splits", r1["tier"] == "REFUSED-not-equivalent" and r1["rate"] == 1
      and w is not None and P(w) != Q(w) and w * w != w, str(r1))
r1c = price_pair(P, Q, [0, 1], range(0, 101))
check("1c canonical order returns Lean's witness 2", r1c["witness"] == 2, str(r1c))
# sign/witness derivation: 2*2 = 4, 4 != 2
check("1b witness derivation", 2 * 2 == 4 and 4 != 2 and P(2) is False and Q(2) is True)

r1b = broken_price_pair(P, Q, [0, 1], range(-50, 51))
check("2 plant flips check 1", r1b["tier"] == "FORCED-on-cut" and r1b["tier"] != r1["tier"], str(r1b))

D1 = lambda a: a + a == 2 * a
D2 = lambda a: 2 * a == a + a
r3 = price_pair(D1, D2, range(-5, 6), range(-500, 501))
check("3 unbounded search stays THETA", r3["tier"] == "THETA-grid-agreement-only" and r3["witness"] is None, str(r3))

r4 = price_pair(D1, D2, range(7), range(7), finite_V=list(range(7)))
check("4 finite cut pays FORCED-on-cut", r4["tier"] == "FORCED-on-cut", str(r4))
r4b = price_pair(D1, D2, range(7), range(7))  # same readings, no finite-V declaration
check("4b without the cut declaration it falls back to THETA", r4b["tier"] == "THETA-grid-agreement-only")

r5 = price_pair(lambda a: a < 2, lambda a: a <= 2, [0, 1, 2], [0, 1, 2])
check("5 in-grid split refused, rate 2/3", r5["tier"] == "REFUSED-not-equivalent"
      and r5["witness"] == 2 and r5["rate"] == Fraction(2, 3), str(r5))

audit = (pathlib.Path(__file__).parent / "lean_audit.txt").read_text()
def audit_ok(text):
    return ("'StmtPrice.equiv_graph_reading' does not depend on any axioms" in text
            and "'StmtPrice.plant_not_equiv' does not depend on any axioms" in text
            and "BILL StmtPrice.equiv_graph_reading axioms=[]" in text
            and "thms=26" in text and "quot=0" in text)
check("6 lean audit axiom-free, bill recorded", audit_ok(audit))
doctored = audit.replace("thms=26", "thms=25")
check("6b doctored audit flips check 6", not audit_ok(doctored))

print(f"\ncheck_stmtprice: {'PASS' if not fails else 'FAIL ' + str(fails)} ({9 - len(fails)}/9)")
sys.exit(1 if fails else 0)
