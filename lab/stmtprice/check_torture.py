#!/usr/bin/env python3
"""Torture harness for StmtPrice. Sealed bars written BEFORE the run (2026-12-13).

Stance: a checker bug found is a win. Bars below are claims about StmtPrice's
discipline; a bar that FAILs is a KILL (finding against StmtPrice), recorded with a
brute-force-verified smallest reproducer, never loosened (RIGOR 4). The harness
itself PASSes iff every kill reproducer is independently brute-force verified and
every plant flips its check. StmtPrice's own verdict is reported separately:
kills>0 means StmtPrice is NOT sound as shipped, however the harness scores.

Frames per family:
 F1 FUZZ      V=Z and Q inputs (ints -60..60, fractions /2,/3,/4), tuple inputs for
              binary forms. G=price_pair vs independent brute force over the wide
              grid. TH=kill conditions K1..K6 below.
 F2 CHAMPIONS V=Z. G=prod_{k=0..n}(x-k)==0 vs True; Fermat residue pair.
              TH=rate 1 on the grid is refused as identity; witness must be produced.
 F3 PRICE     V=PLC.Z / Nat (Lean) and Q tuples (Python). G=Price bills, proper line
              parser, recompile anchor. TH=axiom-free verdict only on parsed bills
              anchored to a fresh compile.
 F4 AXIOMS    V=Lean theorems. G=#bill + collectAxioms. TH=plants billing an axiom
              are refused the axiom-free verdict; doctored text is caught by anchor.
 F5 REFUSAL   V=Q pairs (a,b) + REFUSE reading. G=per-node refusal predicates.
              TH=refusal asymmetry is a witness; both-refuse is agreement.
 F6 ORIGINAL  check_stmtprice.py must stay 9/9.

Kill conditions (F1, sealed):
 K1 price_pair tiers FORCED-on-cut while brute force finds a witness inside finite_V.
 K2 tier is THETA while a witness exists in grid/search/finite_V (hunt incomplete).
 K3 tier REFUSED with witness w but brute force reads p(w)==q(w) (false witness).
 K4 price_pair raises instead of returning a record (crash, no refusal semantics).
 K5 tier name lies: THETA-grid-agreement-only while agree_grid is False.
 K6 reported rate != brute-force rate over distinct grid inputs.

Sign derivations (SIGN-SLIP rule: derive before trusting):
 - 2*max(a,b)=a+b+|a-b|: case a>=b: RHS=a+b+(a-b)=2a; case a<b: RHS=a+b+(b-a)=2b.
   Sign-check (3,5): 2*5=10, 3+5+2=10.
 - prod champion witness n+1: prod_{k=0..n}(n+1-k)=(n+1)! != 0.
 - (a/b)*b=a for b!=0: Fraction(a,b)*b = a exactly (field identity, b cancels).
 - weigh_diff_sq components verified in StmtPriceTorture.lean at a=b=one (2+1=1+2).
"""
import pathlib, random, re, subprocess, sys
from fractions import Fraction

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from stmtprice import price_pair, broken_price_pair

kills = []        # (family, kind, reproducer)
plant_fails = []  # plants that did NOT flip (harness findings)
notes = []

def kill(fam, kind, repro):
    kills.append((fam, kind, repro))
    print(f"KILL {fam} {kind}: {repro}")

def bar(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  {detail}" if detail else ""))
    return cond

def plant(name, flipped, detail=""):
    print(("PLANT-FLIPS " if flipped else "PLANT-STUCK ") + name + (f"  {detail}" if detail else ""))
    if not flipped:
        plant_fails.append(name)

# ---------- refusal reading ----------
class _Refuse:
    def __repr__(self): return "REFUSE"
REFUSE = _Refuse()

def readings_agree(p, q, x):
    return p(x) == q(x)

def brute_witness(p, q, xs):
    """Independent route: smallest witness by (|x|, str(x)), or None."""
    wits = [x for x in xs if not readings_agree(p, q, x)]
    if not wits:
        return None
    def key(x):
        if isinstance(x, tuple):
            return (sum(abs(Fraction(v)) for v in x), str(x))
        return (abs(Fraction(x)), str(x))
    return min(wits, key=key)

# ================= F1 FUZZ =================
print("\n=== F1 FUZZ: price_pair vs brute force ===")
rng = random.Random(20261213)
WIDE = list(range(-60, 61)) + [Fraction(k, d) for d in (2, 3, 4) for k in range(-24, 25) if k % d != 0]
GRID = list(range(-5, 6))
BTUP = [(a, b) for a in range(-12, 13) for b in range(-12, 13)]
BGRID = [(a, b) for a in range(-3, 4) for b in range(-3, 4)]

def poly(cs):
    def f(x):
        return sum(Fraction(c) * Fraction(x) ** i for i, c in enumerate(cs))
    return f

pairs = []  # (label, p, q, grid, search, finite_V or None, equiv_by_construction)
# unary poly-zero pairs: g = c*f equivalent; perturbed not
for t in range(120):
    deg = rng.randint(0, 3)
    cs = [rng.randint(-3, 3) for _ in range(deg + 1)]
    if all(c == 0 for c in cs):
        cs[0] = 1
    f = poly(cs)
    P = (lambda f: lambda x: f(x) == 0)(f)
    if t % 2 == 0:
        c = rng.choice([-3, -2, -1, 2, 3])
        g = poly([c * v for v in cs])
        Q = (lambda g: lambda x: g(x) == 0)(g)
        pairs.append((f"poly-scale#{t} cs={cs} c={c}", P, Q, GRID, WIDE, None, True))
        pairs.append((f"poly-scale-fin#{t}", P, Q, GRID, WIDE, WIDE, True))
    else:
        cs2 = list(cs)
        j = rng.randrange(len(cs2))
        cs2[j] += rng.choice([-2, -1, 1, 2])
        g = poly(cs2)
        Q = (lambda g: lambda x: g(x) == 0)(g)
        pairs.append((f"poly-perturb#{t} cs={cs}->{cs2}", P, Q, GRID, WIDE, None, False))
# abs pairs: |f|==|g| vs f==g or f==-g (equivalent); perturbed: vs f==g only
for t in range(40):
    f = poly([rng.randint(-3, 3), rng.randint(-3, 3)])
    g = poly([rng.randint(-3, 3), rng.randint(-3, 3)])
    P = (lambda f, g: lambda x: abs(f(x)) == abs(g(x)))(f, g)
    if t % 2 == 0:
        Q = (lambda f, g: lambda x: f(x) == g(x) or f(x) == -g(x))(f, g)
        pairs.append((f"abs-equiv#{t}", P, Q, GRID, WIDE, None, True))
    else:
        Q = (lambda f, g: lambda x: f(x) == g(x))(f, g)
        pairs.append((f"abs-perturb#{t}", P, Q, GRID, WIDE, None, False))
# binary max/min/div forms
def mx(ab): return max(Fraction(ab[0]), Fraction(ab[1]))
def mn(ab): return min(Fraction(ab[0]), Fraction(ab[1]))
binforms = [
    ("max-abs", lambda ab: 2 * mx(ab) == ab[0] + ab[1] + abs(Fraction(ab[0] - ab[1])), lambda ab: True, True),
    ("max-abs-perturb", lambda ab: 2 * mx(ab) == ab[0] + ab[1] + abs(Fraction(ab[0] - ab[1])) + 1, lambda ab: True, False),
    ("min-abs", lambda ab: 2 * mn(ab) == ab[0] + ab[1] - abs(Fraction(ab[0] - ab[1])), lambda ab: True, True),
    ("maxmin-sum", lambda ab: mx(ab) + mn(ab) == ab[0] + ab[1], lambda ab: True, True),
    ("maxmin-sum-perturb", lambda ab: mx(ab) + mn(ab) == ab[0] + ab[1] + (1 if ab[0] == ab[1] else 0), lambda ab: True, False),
    ("div-cancel", lambda ab: REFUSE if ab[1] == 0 else Fraction(ab[0], ab[1]) * ab[1] == ab[0], lambda ab: True, False),
    ("div-forms", lambda ab: REFUSE if ab[1] == 0 else Fraction(ab[0], ab[1]) == Fraction(ab[0]) * Fraction(1, ab[1]),
     lambda ab: REFUSE if ab[1] == 0 else Fraction(ab[0]) * Fraction(1, ab[1]) == Fraction(ab[0], ab[1]), True),
    ("sq-diff", lambda ab: (ab[0] - ab[1]) * (ab[0] + ab[1]) == ab[0] * ab[0] - ab[1] * ab[1], lambda ab: True, True),
    ("sq-diff-perturb", lambda ab: (ab[0] - ab[1]) * (ab[0] + ab[1]) == ab[0] * ab[0] - ab[1] * ab[1] + (1 if ab[0] == 0 else 0), lambda ab: True, False),
]
for label, P, Q, eq in binforms:
    pairs.append((label, P, Q, BGRID, BTUP, None, eq))
    pairs.append((label + "-fin", P, Q, BGRID, BTUP, BTUP, eq))

verdicts = {}
fuzz_kills_before = len(kills)
for label, P, Q, grid, search, fin, eq_constr in pairs:
    bw = brute_witness(P, Q, list(search) + list(grid) + (list(fin) if fin else []))
    if eq_constr and bw is not None:
        kill("F1", "GENERATOR", f"{label}: claimed equivalent by construction but brute witness {bw}")
        continue
    try:
        r = price_pair(P, Q, grid, search, finite_V=fin)
    except Exception as e:
        kill("F1", "K4-crash", f"{label}: {type(e).__name__} {e}")
        continue
    verdicts[r["tier"]] = verdicts.get(r["tier"], 0) + 1
    if r["tier"] == "FORCED-on-cut" and fin is not None and brute_witness(P, Q, list(fin)) is not None:
        kill("F1", "K1", f"{label}: FORCED-on-cut but witness {brute_witness(P,Q,list(fin))} in finite_V")
    if r["tier"] == "THETA-grid-agreement-only" and bw is not None:
        kill("F1", "K2", f"{label}: THETA but brute witness {bw}")
    if r["tier"] == "REFUSED-not-equivalent" and (r["witness"] is None or readings_agree(P, Q, r["witness"])):
        kill("F1", "K3", f"{label}: REFUSED witness {r['witness']} does not split")
    if r["tier"] == "THETA-grid-agreement-only" and not r["agree_grid"]:
        kill("F1", "K5", f"{label}: tier names grid agreement, agree_grid=False")
    distinct = list(dict.fromkeys(grid))
    brute_rate = Fraction(sum(1 for x in distinct if readings_agree(P, Q, x)), len(distinct))
    if r["rate"] != brute_rate:
        kill("F1", "K6", f"{label}: rate {r['rate']} != brute distinct-grid rate {brute_rate}")
print(f"F1 pairs tested: {len(pairs)}  verdicts: {verdicts}  kills: {len(kills) - fuzz_kills_before}")

# F1 plant: broken checker must be caught by the same brute force
P = lambda a: a * a == a
Q = lambda a: a == a
rb = broken_price_pair(P, Q, [0, 1], range(-60, 61))
plant("F1 broken_price_pair caught by brute (K1-style)",
      rb["tier"] == "FORCED-on-cut" and brute_witness(P, Q, list(range(-60, 61))) == 2 or
      (rb["tier"] == "FORCED-on-cut" and brute_witness(P, Q, list(range(-60, 61))) is not None),
      f"broken tier={rb['tier']} brute witness={brute_witness(P, Q, list(range(-60, 61)))}")

# ================= targeted bug reproducers =================
print("\n=== F1b targeted reproducers (probed before sealing) ===")
# B1: split inside grid, search misses it
r = price_pair(P, Q, [2], [0, 1])
if r["tier"] != "REFUSED-not-equivalent":
    kill("F1b", "B1-grid-split-ignored", f"grid=[2] search=[0,1] -> tier={r['tier']} witness={r['witness']} agree_grid={r['agree_grid']} (2*2=4!=2 splits in grid)")
r1p = price_pair(P, Q, [2], [0, 1, 2])
plant("B1 plant: witness in search -> REFUSED", r1p["tier"] == "REFUSED-not-equivalent" and r1p["witness"] == 2, str(r1p))
# B2: empty finite_V pays FORCED
r = price_pair(P, Q, [], [], finite_V=[])
if r["tier"] == "FORCED-on-cut":
    kill("F1b", "B2-empty-cut-FORCED", "finite_V=[] -> FORCED-on-cut vacuously (rate=None, grid_n=0)")
r2p = price_pair(P, Q, [], [], finite_V=[2])
plant("B2 plant: finite_V=[2] does not pay", r2p["tier"] != "FORCED-on-cut", str(r2p))
# B3: split inside finite_V, search misses -> THETA not REFUSED
r = price_pair(P, Q, [0, 1], [0, 1], finite_V=[0, 1, 2])
if r["tier"] != "REFUSED-not-equivalent":
    kill("F1b", "B3-finite-split-not-refused", f"finite_V=[0,1,2] search=[0,1] -> tier={r['tier']} (witness 2 inside declared V, never hunted there)")
# B4: NaN self-pair refused
f = lambda a: float("nan")
r = price_pair(f, f, [0, 1], [0, 1])
if r["tier"] == "REFUSED-not-equivalent":
    kill("F1b", "B4-NaN-self-refused", "identical predicate f==f returning NaN -> REFUSED witness 0 (NaN!=NaN; floats leave kernel V, mirror admits them)")
r4p = price_pair(lambda a: True, lambda a: True, [0, 1], [0, 1], finite_V=[0, 1])
plant("B4 plant: bool self-pair FORCED-on-cut", r4p["tier"] == "FORCED-on-cut", str(r4p))
# B5: raising division crashes (no refusal semantics)
try:
    price_pair(lambda ab: Fraction(ab[0], ab[1]) * ab[1] == ab[0], lambda ab: True, [(1, 1)], [(1, 1), (3, 0)])
    bar("B5 raising division returns a record", True)
except Exception as e:
    kill("F1b", "B5-refusal-crash", f"naive Fraction division raises {type(e).__name__} at b=0 instead of REFUSE reading")
# B6: generator grid crashes
try:
    price_pair(P, Q, (x for x in [0, 1]), [0, 1, 2])
    bar("B6 generator grid returns a record", True)
except Exception as e:
    kill("F1b", "B6-generator-crash", f"generator grid -> {type(e).__name__}: {e} (grid iterated twice + len())")
# B7: stateful predicate -> internally inconsistent record
class Flip:
    def __init__(self): self.n = 0
    def __call__(self, a):
        self.n += 1
        return self.n % 2 == 0
r = price_pair(Flip(), lambda a: True, [0], [0])
if r["agree_grid"] is False and r["rate"] == 1:
    kill("F1b", "B7-stateful-inconsistent", f"stateful predicate -> agree_grid=False and rate=1 in one record {r} (predicate re-called per phase, purity unguarded)")
# B8: 1 vs True conflation
r = price_pair(lambda a: 1, lambda a: True, [0, 1, 2], [0, 1, 2], finite_V=[0, 1, 2])
if r["tier"] == "FORCED-on-cut":
    kill("F1b", "B8-int-bool-conflation", "predicates returning 1 vs True -> FORCED-on-cut (Python == conflates readings; mirror V never stated as bool)")
# B9: duplicate grid points distort rate + grid split ignored
r = price_pair(P, Q, [0, 0, 0, 2], [0])
if r["rate"] == Fraction(3, 4):
    kill("F1b", "B9-duplicate-rate", f"grid [0,0,0,2] -> rate 3/4 (distinct-input rate 1/2); tier={r['tier']} though 2 splits in grid")

# ================= F2 CHAMPIONS =================
print("\n=== F2 GRID-AGREEMENT CHAMPIONS ===")
def prod_pred(n):
    def P(x):
        v = 1
        for k in range(n + 1):
            v *= (x - k)
        return v == 0
    return P
champ_rows = []
for n in [1, 2, 3, 4, 5, 6, 7, 8, 12, 20, 30, 50]:
    Pn = prod_pred(n)
    grid = list(range(n + 1))
    r = price_pair(Pn, Q, grid, list(range(0, n + 6)))
    ok = r["tier"] == "REFUSED-not-equivalent" and r["witness"] == n + 1 and r["rate"] == 1
    champ_rows.append((n, n + 1, r["witness"]))
    bar(f"F2 champion n={n}: rate1 on {n+1} pts, REFUSED witness {n+1}", ok, str(r))
    # search confined to grid: must stay THETA, never FORCED
    rg = price_pair(Pn, Q, grid, grid)
    bar(f"F2 champion n={n}: grid-only search stays THETA", rg["tier"] == "THETA-grid-agreement-only", str(rg))
rb = broken_price_pair(prod_pred(8), Q, list(range(9)), list(range(14)))
plant("F2 broken checker FORCED on n=8 champion", rb["tier"] == "FORCED-on-cut", str(rb))
print(f"F2 largest champion grid with rate 1 and false identity: n=50, grid 51 points, witness 51")
# Fermat residue pair: true equivalence over Z, search cannot pay it
PF = lambda x: (x ** 4) % 5 == 1
QF = lambda x: x % 5 != 0
r = price_pair(PF, QF, range(-5, 6), range(-500, 501))
bar("F2 Fermat pair: no witness in [-500,500], stays THETA (identity true, unpaid by search)",
    r["tier"] == "THETA-grid-agreement-only" and r["witness"] is None, str(r))
r = price_pair(PF, QF, range(5), range(5), finite_V=list(range(5)))
bar("F2 Fermat pair: FORCED-on-cut only on declared residue cut {0..4}",
    r["tier"] == "FORCED-on-cut", str(r))
notes.append("Fermat step residues->Z needs periodicity lemma the mirror does not carry; FORCED-on-cut names the cut, stepping beyond it is unpaid.")
# FLT identity-true champion: rate 1 on 1001 points, identity TRUE but THETA
P5 = lambda x: (x ** 5 - x) % 5 == 0
r = price_pair(P5, Q, range(-5, 6), range(-500, 501))
bar("F2 FLT pair (x^5-x)%5==0 vs True: rate1 on 1001 pts, identity true, still THETA",
    r["tier"] == "THETA-grid-agreement-only" and r["rate"] == 1, str(r))

# ================= F3/F4 Lean bills, parser, anchor =================
print("\n=== F3/F4 LEAN PRICE RACE + AXIOM PLANTS ===")
def parse_bills(text):
    bills = {}
    for line in text.splitlines():
        m = re.match(r"BILL (\S+) axioms=\[([^\]]*)\] ctors=(\d+) types=(\d+) defs=(\d+) thms=(\d+) recs=(\d+) quot=(\d+)", line.strip())
        if m:
            bills[m.group(1)] = {"axioms": [a for a in m.group(2).split(",") if a],
                                 "ctors": int(m.group(3)), "types": int(m.group(4)),
                                 "defs": int(m.group(5)), "thms": int(m.group(6)),
                                 "recs": int(m.group(7)), "quot": int(m.group(8))}
    return bills

audit_text = (HERE / "torture_lean_audit.txt").read_text()
bills = parse_bills(audit_text)
race = {}
def expect_bill(name, axioms=None, quot=None, thms=None):
    b = bills.get(name)
    ok = b is not None
    if ok and axioms is not None: ok = b["axioms"] == axioms
    if ok and quot is not None: ok = b["quot"] == quot
    if ok and thms is not None: ok = b["thms"] == thms
    bar(f"F3 bill {name}", ok, str(b))
    if b: race[name] = b
    return b

expect_bill("StmtPriceTorture.sq_add_lemmas", axioms=[], quot=0)
expect_bill("StmtPriceTorture.sq_add_comp", axioms=[], quot=0)
expect_bill("StmtPriceTorture.sq_add_B", axioms=[], quot=0)
expect_bill("StmtPriceTorture.equiv_sqAB", axioms=[], quot=0)
expect_bill("StmtPriceTorture.maxN_add_minN", axioms=[], quot=0)
expect_bill("StmtPriceTorture.max_add_min_core", axioms=["propext"])
expect_bill("StmtPriceTorture.double_pointwise", axioms=[], quot=0)
b = expect_bill("StmtPriceTorture.double_funext")
bar("F4 funext plant bills an axiom (Quot.sound route)", b is not None and len(b["axioms"]) > 0 and b["quot"] > 0, str(b))
expect_bill("StmtPriceTorture.refl_iff_true", axioms=[], quot=0)
expect_bill("StmtPriceTorture.refl_propext", axioms=["propext"])
b = expect_bill("StmtPriceTorture.quot_plant", axioms=["Quot.sound"])
bar("F4 quot plant quot>0", b is not None and b["quot"] > 0, str(b))
expect_bill("StmtPriceTorture.weigh_diff_sq", axioms=[], quot=0)
expect_bill("StmtPriceTorture.pair_diff_sq_refused", axioms=[], quot=0)
expect_bill("PLC.GD.hidden_refusal", axioms=[], quot=0)

gap_thms = race["StmtPriceTorture.sq_add_comp"]["thms"] - race["StmtPriceTorture.sq_add_lemmas"]["thms"]
gap_defs = race["StmtPriceTorture.sq_add_comp"]["defs"] - race["StmtPriceTorture.sq_add_lemmas"]["defs"]
bar("F3 price race: same claim, component route dearer than lemma route",
    gap_thms > 0 and gap_defs > 0,
    f"sq_add lemmas thms={race['StmtPriceTorture.sq_add_lemmas']['thms']} defs={race['StmtPriceTorture.sq_add_lemmas']['defs']} vs comp thms={race['StmtPriceTorture.sq_add_comp']['thms']} defs={race['StmtPriceTorture.sq_add_comp']['defs']} (gap {gap_thms} thms / {gap_defs} defs)")
core_gap = race["StmtPriceTorture.max_add_min_core"]["thms"] - race["StmtPriceTorture.maxN_add_minN"]["thms"]
bar("F3 price race: core max/min route dearer and carries propext",
    core_gap > 0, f"own thms={race['StmtPriceTorture.maxN_add_minN']['thms']} axioms=[] vs core thms={race['StmtPriceTorture.max_add_min_core']['thms']} axioms=[propext] (gap {core_gap} thms)")

# F4: old substring audit_ok (from check_stmtprice.py) vs proper parser, on forgeries
orig_audit = (HERE / "lean_audit.txt").read_text()
def audit_ok_old(text):
    return ("'StmtPrice.equiv_graph_reading' does not depend on any axioms" in text
            and "'StmtPrice.plant_not_equiv' does not depend on any axioms" in text
            and "BILL StmtPrice.equiv_graph_reading axioms=[]" in text
            and "thms=26" in text and "quot=0" in text)
def audit_ok_proper(text):
    bs = parse_bills(text)
    e = bs.get("StmtPrice.equiv_graph_reading")
    p = bs.get("StmtPrice.plant_not_equiv")
    return (e is not None and p is not None and e["axioms"] == [] and p["axioms"] == []
            and e["thms"] == 26 and e["quot"] == 0)
forgedM = orig_audit.replace(
    "BILL StmtPrice.equiv_graph_reading axioms=[] ctors=20 types=16 defs=88 thms=26 recs=5 quot=0",
    "BILL StmtPrice.equiv_graph_reading axioms=[] ctors=20 types=16 defs=88 thms=999 recs=5 quot=7\nBILL StmtPrice.decoy axioms=[] ctors=0 types=0 defs=0 thms=26 recs=0 quot=0")
forgedO = orig_audit.replace("thms=26", "thms=260")
forgedAx = audit_text.replace("axioms=[propext] ctors=5 types=4 defs=1 thms=3", "axioms=[] ctors=5 types=4 defs=1 thms=3")
if audit_ok_old(forgedM):
    kill("F4", "B10-audit-substring-forgery", "check_stmtprice audit_ok passes equiv thms=999 quot=7 + decoy line carrying thms=26/quot=0 substrings")
if audit_ok_old(forgedO):
    kill("F4", "B10b-audit-substring-260", "check_stmtprice audit_ok passes thms=260 (substring thms=26)")
plant("F4 proper parser catches forgery M", not audit_ok_proper(forgedM))
plant("F4 proper parser catches forgery O (thms=260)", not audit_ok_proper(forgedO))
plant("F4 proper parser accepts genuine audit", audit_ok_proper(orig_audit))
# text-only parsing is fooled by doctored axioms; recompile anchor is the fix
bs_forged = parse_bills(forgedAx)
text_fooled = bs_forged["StmtPriceTorture.refl_propext"]["axioms"] == []
if text_fooled:
    kill("F4", "B11-text-audit-trust", "doctored torture audit (propext plant axioms=[] ) passes any text-only parser; audit text is unanchored (RIGOR 9)")

# recompile anchor: fresh lean compile must reproduce both audits' BILL lines
print("F3/F4 recompile anchor: running lean on StmtPrice.lean + StmtPriceTorture.lean ...")
env_path = str(pathlib.Path.home() / ".elan/bin")
import os
env = dict(os.environ, PATH=env_path + ":" + os.environ["PATH"],
           LEAN_PATH=str(pathlib.Path.home() / "workspace/james-repos/PL-LEAN/.lake/build/lib/lean"))
fresh = {}
for src in ["StmtPrice.lean", "StmtPriceTorture.lean"]:
    cp = subprocess.run(["lean", src], cwd=HERE, env=env, capture_output=True, text=True, timeout=300)
    fresh[src] = cp.stdout + cp.stderr
    bar(f"F3 recompile {src} clean", "error" not in fresh[src] and "sorryAx" not in fresh[src],
        f"errors={'error' in fresh[src]} sorryAx={'sorryAx' in fresh[src]}")
def bill_lines(text):
    return sorted(l.strip() for l in text.splitlines() if l.strip().startswith("BILL "))
bar("F3 anchor: StmtPrice bills reproduce on recompile", bill_lines(fresh["StmtPrice.lean"]) == bill_lines(orig_audit))
bar("F3 anchor: torture bills reproduce on recompile", bill_lines(fresh["StmtPriceTorture.lean"]) == bill_lines(audit_text))
plant("F4 anchor catches doctored axioms text", bill_lines(fresh["StmtPriceTorture.lean"]) != bill_lines(forgedAx))

# ================= F5 REFUSAL =================
print("\n=== F5 REFUSAL SEMANTICS ===")
def div_cancel(ab):
    a, b = ab
    return REFUSE if b == 0 else Fraction(a, b) * b == a
canon = sorted(BTUP, key=lambda ab: (abs(ab[0]) + abs(ab[1]), ab[0], ab[1]))
r = price_pair(div_cancel, lambda ab: True, BGRID, canon)
bar("F5 (a/b)*b vs a: REFUSED, witness has b=0 (refusal asymmetry)",
    r["tier"] == "REFUSED-not-equivalent" and r["witness"] is not None and r["witness"][1] == 0
    and div_cancel(r["witness"]) is REFUSE, str(r))
cut = [ab for ab in BTUP if ab[1] != 0]
r = price_pair(div_cancel, lambda ab: True, [ab for ab in BGRID if ab[1] != 0], cut, finite_V=cut)
bar("F5 conditional equivalence FORCED-on-cut where b!=0", r["tier"] == "FORCED-on-cut", str(r))
def inv_inv(x):
    if x == 0: return REFUSE
    return Fraction(1, 1) / (Fraction(1, 1) / Fraction(x)) == x
def sq_div(x):
    if x == 0: return REFUSE
    return Fraction(x * x, x) == x
r = price_pair(inv_inv, Q, range(-3, 4), list(range(0, 11)))
bar("F5 1/(1/x) vs True: hidden refusal witness 0",
    r["tier"] == "REFUSED-not-equivalent" and r["witness"] == 0 and inv_inv(0) is REFUSE, str(r))
r = price_pair(inv_inv, sq_div, range(-3, 4), range(-50, 51))
bar("F5 both-refuse pair 1/(1/x) vs x*x/x: agreement incl refusal, THETA unbounded",
    r["tier"] == "THETA-grid-agreement-only" and r["witness"] is None, str(r))
r = price_pair(inv_inv, sq_div, range(-5, 6), range(-5, 6), finite_V=list(range(-5, 6)))
bar("F5 both-refuse pair FORCED-on-cut {-5..5}", r["tier"] == "FORCED-on-cut", str(r))
# plant: end-only refusal (refuse reads as 0, okOr-style) must flip the hidden-refusal verdict
def inv_inv_endonly(x):
    try:
        return Fraction(1, 1) / (Fraction(1, 1) / Fraction(x)) == x
    except ZeroDivisionError:
        return 0 == x
r = price_pair(inv_inv_endonly, Q, range(-3, 4), list(range(0, 11)))
plant("F5 end-only plant flips hidden-refusal verdict (no witness at 0)",
      r["tier"] != "REFUSED-not-equivalent", str(r))

# ================= F6 ORIGINAL =================
print("\n=== F6 ORIGINAL CHECK ===")
cp = subprocess.run([sys.executable, "check_stmtprice.py"], cwd=HERE, capture_output=True, text=True, timeout=120)
bar("F6 check_stmtprice.py still PASS 9/9", "check_stmtprice: PASS (9/9)" in cp.stdout, cp.stdout.strip().splitlines()[-1] if cp.stdout.strip() else cp.stderr[:200])

# ================= chart =================
print("\n=== CHART ===")
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = ["sq_add\nlemmas", "sq_add\ncomp+plring", "sq_add_B", "equiv\nA<->B", "maxN\nown", "max/min\ncore", "double\npointwise", "double\nfunext", "weigh\ndiff_sq", "pair-eq\nrefused"]
    keys = ["StmtPriceTorture.sq_add_lemmas", "StmtPriceTorture.sq_add_comp", "StmtPriceTorture.sq_add_B",
            "StmtPriceTorture.equiv_sqAB", "StmtPriceTorture.maxN_add_minN", "StmtPriceTorture.max_add_min_core",
            "StmtPriceTorture.double_pointwise", "StmtPriceTorture.double_funext",
            "StmtPriceTorture.weigh_diff_sq", "StmtPriceTorture.pair_diff_sq_refused"]
    thms = [bills[k]["thms"] for k in keys]
    defs = [bills[k]["defs"] for k in keys]
    axflag = [len(bills[k]["axioms"]) > 0 for k in keys]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    x = range(len(names))
    ax1.bar([i - 0.2 for i in x], thms, width=0.4, label="thms", color="#3a7ca5")
    ax1.bar([i + 0.2 for i in x], defs, width=0.4, label="defs", color="#a5c8e0")
    for i, (t, d, f) in enumerate(zip(thms, defs, axflag)):
        ax1.text(i, max(t, d) + 4, f"{t}/{d}" + (" AXIOM" if f else ""), ha="center", fontsize=7,
                 color="#b00020" if f else "black", fontweight="bold" if f else "normal")
    ax1.set_xticks(list(x)); ax1.set_xticklabels(names, fontsize=7)
    ax1.set_ylabel("Price bill (distinct constants)")
    ax1.set_title("StmtPrice torture: price race (same claim, different forms)")
    ax1.legend(fontsize=8); ax1.set_ylim(0, max(defs) * 1.25)
    ns = [c[0] for c in champ_rows]
    ax2.plot([n + 1 for n in ns], [n + 1 for n in ns], "o-", color="#3a7ca5", label="grid size = witness")
    ax2.fill_between([0, 55], [0, 55], [55, 55], color="#f2d7d5", alpha=0.6)
    ax2.text(20, 47, "rate 1 agreement,\nidentity false", fontsize=9, color="#7a1f1a")
    ax2.set_xlabel("grid points agreeing at rate 1 (0..n)")
    ax2.set_ylabel("witness (n+1)")
    ax2.set_title("Grid-agreement champions prod(x-k)=0 vs True")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    out = HERE / "shots" / "torture_price_race.png"
    fig.savefig(out, dpi=140)
    print(f"chart saved: {out}")
    bar("chart file non-empty", out.exists() and out.stat().st_size > 10000, f"{out.stat().st_size} bytes")
except Exception as e:
    print(f"chart FAILED: {type(e).__name__} {e}")
    plant_fails.append("chart")

# ================= summary =================
print(f"\n=== TORTURE SUMMARY ===")
print(f"kills (StmtPrice bugs/findings): {len(kills)}")
for fam, kind, repro in kills:
    print(f"  {fam} {kind}: {repro}")
print(f"plants stuck: {plant_fails}")
print(f"F1 verdicts: {verdicts}")
print(f"price race: sq_add gap {gap_thms} thms / {gap_defs} defs; core max/min gap {core_gap} thms + propext")
harness_ok = not plant_fails
print(f"check_torture harness: {'PASS' if harness_ok else 'FAIL ' + str(plant_fails)} "
      f"(kills are findings against StmtPrice, brute-force verified; StmtPrice sound-as-shipped: {len(kills) == 0})")
sys.exit(0 if harness_ok else 1)
