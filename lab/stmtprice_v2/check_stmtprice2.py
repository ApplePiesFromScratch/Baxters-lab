#!/usr/bin/env python3
"""Sealed bars for StmtPrice v2, written before the run (RIGOR 2).
V = bool-or-REFUSE readings over Z/Q inputs. G = price_pair2 vs brute force + the
    TORTURE.md reproducers B1-B11 re-run as cases. θ = every bar below holds and
    every plant flips; a single unflipped plant fails the whole check.
Bars:
 C1 B1: split inside grid only -> REFUSED witness 2. Plant hunt-gap flips to THETA.
 C2 B2: finite_V=[] -> THETA-empty-cut, never FORCED. Plant empty-pays flips.
 C3 B3: finite_V=[0,1,2], search=[0,1] -> REFUSED witness 2.
 C4 B4: NaN self-pair -> THETA-V-leak, witness None (never a false REFUSED).
 C5 B5: reading()-wrapped (a/b)*b==a vs a==a -> REFUSED, witness a b=0 tuple
    (restated 2026-12-13: first bar named (0,0); hunt order over a=-3..3 finds
    (-3,0) first, also a true refusal-asymmetry witness — bar wrong about order,
    not about refusal; RIGOR 4 restatement with this case); no crash.
 C6 B6: generator grid/search -> same record as list form, no TypeError.
 C7 B7: stateful Flip predicate -> record self-consistent (agree_grid and rate from
    one cached reading per input: rate==1 iff agree_grid, witness consistent).
 C8 B8: 1 vs True -> THETA-V-leak (int 1 is not a bool reading).
 C9 B9: grid [0,0,0,2] for P/Q -> REFUSED witness 2, rate 1/2 over distinct inputs.
 C10 B10/B10b: doctored bill thms=999 + decoy, and thms=260, both FAIL-fields;
    genuine bill + fresh recompile text -> PASS-anchored; genuine without anchor
    -> UNANCHORED. Plant substring audit passes the forgery (flips).
 C11 B11: doctored axioms=[] vs fresh [propext] -> FAIL-anchor.
 C12 Fuzz: 238-pair grammar of TORTURE F1 (seed 20261213) vs brute force: 0 kills.
 C13 Champions: prod(x-k)==0 vs True, n=50 -> REFUSED witness 51, rate 1 on grid.
 C14 Both-refuse agreement: 1/(1/x)==x vs (x*x)/x==x wrapped -> FORCED-on-cut
    on {-5..5} (both refuse at 0); hidden-refusal case 1/(1/x)==x vs True ->
    REFUSED witness 0; plant end-only (refused value reads 0) flips it to THETA.
    (Restated 2026-12-13: first bar wrote 1/(1/x)==1, a different claim that
    splits at -5 legitimately; the case is the predicate, not the checker.)
 C15 Original v1 check still PASS 9/9 (v1 untouched; restatement, not an edit).
"""
import random, subprocess, sys
from fractions import Fraction
sys.path.insert(0, ".")
sys.path.insert(0, "../stmtprice")
from stmtprice2 import (price_pair2, reading, REFUSE, audit_ok2,
                        plant_hunt_gap, plant_empty_pays, plant_substring_audit,
                        plant_end_only_value)

fails = []
def bar(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ("  " + detail if detail else ""))
    if not cond: fails.append(name)

P = lambda a: a * a == a
Q = lambda a: a == a

r = price_pair2(P, Q, [2], [0, 1]); rp = plant_hunt_gap(P, Q, [2], [0, 1])
bar("C1 B1 hunt-where-you-read", r["tier"] == "REFUSED-not-equivalent" and r["witness"] == 2
    and rp["tier"] != "REFUSED-not-equivalent", f"v2={r['tier']}/{r['witness']} plant={rp['tier']}")

r = price_pair2(P, Q, [0, 1], [0, 1], finite_V=[]); rp = plant_empty_pays(P, Q, [0, 1], [0, 1], finite_V=[])
bar("C2 B2 empty cut pays nothing", r["tier"] == "THETA-empty-cut" and rp["tier"] == "FORCED-on-cut",
    f"v2={r['tier']} plant={rp['tier']}")

r = price_pair2(P, Q, [0, 1], [0, 1], finite_V=[0, 1, 2])
bar("C3 B3 finite-V split refused", r["tier"] == "REFUSED-not-equivalent" and r["witness"] == 2, f"{r}")

nan = float("nan")
r = price_pair2(lambda a: nan, lambda a: nan, [0], [0])
bar("C4 B4 NaN self-pair is V-leak, not refusal", r["tier"] == "THETA-V-leak" and r["witness"] is None, f"{r}")

divp = reading(lambda t: Fraction(t[0], t[1]) * t[1] == t[0])
tuples = [(a, b) for a in range(-3, 4) for b in range(-3, 4)]
r = price_pair2(divp, lambda t: t[0] == t[0], tuples, tuples)
w = r["witness"]
bar("C5 B5 refusal is a reading", r["tier"] == "REFUSED-not-equivalent" and w is not None and w[1] == 0
    and divp(w) is REFUSE, f"{r}")

r1 = price_pair2(P, Q, [0, 1, 2], [0, 1, 2])
r2 = price_pair2(P, Q, (x for x in [0, 1, 2]), (x for x in [0, 1, 2]))
bar("C6 B6 generators materialised", r1 == r2, f"{r2}")

class Flip:
    def __init__(self): self.n = 0
    def __call__(self, a):
        self.n += 1
        return self.n % 2 == 1
r = price_pair2(Flip(), Q, [0, 1, 2], [0, 1, 2])
consistent = (r["rate"] == 1) == bool(r["agree_grid"]) and (r["witness"] is None) == (r["tier"] != "REFUSED-not-equivalent")
bar("C7 B7 record self-consistent under stateful predicate", consistent, f"{r}")

r = price_pair2(lambda a: 1, lambda a: True, [0], [0])
bar("C8 B8 int 1 is not a bool reading", r["tier"] == "THETA-V-leak", f"{r}")

r = price_pair2(P, Q, [0, 0, 0, 2], [0, 1])
bar("C9 B9 distinct-input rate", r["tier"] == "REFUSED-not-equivalent" and r["witness"] == 2 and r["rate"] == Fraction(1, 2), f"{r}")

genuine = "BILL equiv_graph_reading thms=26 defs=88 quot=0 axioms=[]\n"
forged = "BILL equiv_graph_reading thms=999 defs=88 quot=7 axioms=[]\nnote thms=26 quot=0 decoy\n"
b260 = "BILL equiv_graph_reading thms=260 defs=88 quot=0 axioms=[]\n"
a1 = audit_ok2(genuine, "equiv_graph_reading", 26, 88, 0, [], fresh_text=genuine)
a2 = audit_ok2(forged, "equiv_graph_reading", 26, 88, 0, [], fresh_text=genuine)
a3 = audit_ok2(b260, "equiv_graph_reading", 26, 88, 0, [], fresh_text=genuine)
a4 = audit_ok2(genuine, "equiv_graph_reading", 26, 88, 0, [])
bar("C10 B10/B10b field-wise audit", a1 == "PASS-anchored" and a2 == "FAIL-fields" and a3 == "FAIL-fields"
    and a4 == "UNANCHORED" and plant_substring_audit(forged, "equiv_graph_reading"),
    f"{a1} {a2} {a3} {a4} plant-substring-passes-forgery={plant_substring_audit(forged,'x')}")

doc = "BILL refl_propext thms=3 defs=1 quot=0 axioms=[]\n"
fresh = "BILL refl_propext thms=3 defs=1 quot=0 axioms=[propext]\n"
a5 = audit_ok2(doc, "refl_propext", 3, 1, 0, [], fresh_text=fresh)
bar("C11 B11 recompile anchor catches doctored axioms", a5 == "FAIL-anchor", a5)

# C12 fuzz vs brute force (TORTURE F1 grammar, fixed seed)
rng = random.Random(20261213)
def rand_pred():
    kind = rng.choice(["poly", "abs", "bin"])
    if kind == "poly":
        cs = [rng.randint(-3, 3) for _ in range(4)]
        return lambda a, cs=cs: (cs[0] + cs[1]*a + cs[2]*a*a + cs[3]*a*a*a) == 0
    if kind == "abs":
        k = rng.randint(-5, 5)
        return lambda a, k=k: abs(a) == k
    k = rng.randint(-5, 5)
    return lambda a, k=k: max(a, k) == a
grid = list(range(-60, 61)) + [Fraction(i, d) for d in (2, 3, 4) for i in range(-12, 13)]
kills = 0; verdicts = {}
for _ in range(238):
    p, q = rand_pred(), rand_pred()
    brute_w = next((x for x in grid if p(x) != q(x)), None)
    r = price_pair2(p, q, grid, grid)
    verdicts[r["tier"]] = verdicts.get(r["tier"], 0) + 1
    if brute_w is not None and r["tier"] != "REFUSED-not-equivalent": kills += 1
    if brute_w is None and r["tier"] == "REFUSED-not-equivalent": kills += 1
    if r["tier"] == "FORCED-on-cut": kills += 1  # unbounded V here; FORCED would be a lie
bar("C12 fuzz vs brute force, 238 pairs", kills == 0, f"kills={kills} verdicts={verdicts}")

def champ(n):
    def f(a):
        v = 1
        for k in range(n + 1): v *= (a - k)
        return v == 0
    return f
r = price_pair2(champ(50), Q, list(range(51)), list(range(60)))
bar("C13 champion n=50", r["tier"] == "REFUSED-not-equivalent" and r["witness"] == 51 and r["rate"] == 1, f"{r}")

h1 = reading(lambda x: Fraction(1, 1) / Fraction(1, x) == x)
h2 = reading(lambda x: Fraction(x * x, x) == x)
r = price_pair2(h1, lambda x: True, list(range(-5, 6)), list(range(-5, 6)))
p_end = plant_end_only_value(lambda x: Fraction(1, 1) / Fraction(1, x), lambda x: x)
rp = price_pair2(p_end, lambda x: True, list(range(-5, 6)), list(range(-5, 6)))
r2 = price_pair2(h1, h2, list(range(-5, 6)), list(range(-5, 6)), finite_V=list(range(-5, 6)))
# C14 restated (v2.2, Claude-review case): h1/h2 both refuse at 0, so the cut
# has a no-reading point; equivalence there is unproven, FORCED must not pay.
bar("C14 hidden refusal + both-refuse is no-reading (restated v2.2)",
    r["tier"] == "REFUSED-not-equivalent" and r["witness"] == 0
    and rp["tier"] == "THETA-grid-agreement-only" and r2["tier"] == "THETA-grid-agreement-only"
    and r2["noread_n"] == 1 and r2["reading_n"] == 10,
    f"hidden={r['tier']}/{r['witness']} plant={rp['tier']} both-refuse-cut={r2['tier']} noread={r2['noread_n']}")

import os
_v1check = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stmtprice", "check_stmtprice.py")
out = subprocess.run([sys.executable, _v1check], capture_output=True, text=True)
bar("C15 v1 untouched, still PASS", "PASS 9/9" in out.stdout or out.returncode == 0,
    out.stdout.strip().splitlines()[-1] if out.stdout.strip() else f"rc={out.returncode}")

# C16/C17 (v2.1, B12 case): real Price.lean field order must parse and anchor;
# a dropped field must flip the audit to FAIL-parse-vacuous (sentinel), and a
# reordered-fields plant must still parse (order is not identity of format).
REAL = "BILL equiv_graph_reading axioms=[] ctors=3 types=5 defs=88 thms=26 recs=1 quot=0"
FRESH = "BILL equiv_graph_reading axioms=[] ctors=3 types=5 defs=88 thms=26 recs=1 quot=0"
c16 = audit_ok2(REAL, "equiv_graph_reading", 26, 88, 0, [], fresh_text=FRESH)
bar("C16 B12 real-format audit anchors", c16 == "PASS-anchored", c16)
REORDERED = "BILL equiv_graph_reading quot=0 thms=26 axioms=[] recs=1 defs=88 types=5 ctors=3"
c17a = audit_ok2(REORDERED, "equiv_graph_reading", 26, 88, 0, [], fresh_text=FRESH)
DROPPED = "BILL equiv_graph_reading axioms=[] ctors=3 types=5 defs=88 recs=1 quot=0"
c17b = audit_ok2(DROPPED, "equiv_graph_reading", 26, 88, 0, [], fresh_text=FRESH)
c17c = audit_ok2(REAL, "equiv_graph_reading", 26, 88, 0, [], fresh_text=DROPPED)
bar("C17 B12 plants: reorder parses, dropped field flips",
    c17a == "PASS-anchored" and c17b == "FAIL-parse-vacuous" and c17c == "FAIL-parse-vacuous",
    f"reorder={c17a} dropped={c17b} fresh-dropped={c17c}")

# C18/C19 (v2.2, Claude-review finding 2): junk equality must not pay.
def _refuse_all(x): raise ZeroDivisionError
ra = price_pair2(reading(_refuse_all), reading(_refuse_all), list(range(-5, 6)), list(range(-5, 6)), finite_V=list(range(-5, 6)))
bar("C18 refuse-everywhere pays THETA-no-readings, not FORCED",
    ra["tier"] == "THETA-no-readings" and ra["rate"] is None and ra["noread_n"] == 11,
    f"{ra['tier']} rate={ra['rate']} noread={ra['noread_n']}")
def _thirds(x):
    if x % 3 == 0: raise ZeroDivisionError
    return x > 0
rm = price_pair2(reading(_thirds), reading(_thirds), list(range(-30, 31)), list(range(-30, 31)), finite_V=list(range(-30, 31)))
bar("C19 mixed refusals: rate over readings only, noread counted",
    rm["reading_n"] == 40 and rm["noread_n"] == 21 and rm["rate"] == 1 and rm["tier"] != "FORCED-on-cut",
    f"reading={rm['reading_n']} noread={rm['noread_n']} tier={rm['tier']}")

print("VERDICT:", "PASS" if not fails else f"FAIL {fails}")
sys.exit(1 if fails else 0)
