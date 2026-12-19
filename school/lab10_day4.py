#!/usr/bin/env python3
"""Lesson 10 confirmation v2 — loop resistors (2026-12-20).

Bars sealed in school/SEAL_2026-12-20-lesson10-confirmation-v2.md
on the evening of 2026-12-19, before this script was run. The
first run of this script is the confirmation reading: clean
first run closes Lesson 10 on the exercise cut; any miss keeps
PARTIAL CLOSURE with the miss in the record.

Why v2: the 2026-12-19 confirmation missed B2b as sealed —
its poles were named on the value cut while restoration
prices on the accuracy cut (CUT-SLIP in the bar's design,
caught by the plant). B2b is restated here in the theta-native
margin/distance form named in the 2026-12-19 report, with a
c-sweep monotonicity plant guard. No other bar moves.

Fresh live case: the 2026-12-19 cancer-scan v2 finding — the
consistent-histories claim billed off-diagonals "exactly
zero" while its check read only the unstated U=identity
surface cut; admitting evolution, the witness reads
D=-144/625. A scoped reading billed in unscoped language:
the check's parameters wore the domain's clothes.

V: Loop Meter readings in [0,1] (exact rationals, grid 10000)
   plus the eight-step mapping below.
G: the eight poster operators in fallacies/loop_meter/loop_meter.py;
   the mapping checker reads step presence, named resistor, and
   whether the break reads the billing domain (the
   discriminating variable of this case).
THETA: cycles=0 refuses; a break that does not move across the
   h boundary is refused premise-unused; an incomplete mapping
   is refused, never partially credited.
Falsifier: the soothe plant ignites at a hostile arm, the
partial margin or distance reads at or beyond either pole,
the c-sweep margin ordering flips, a mapping plant passes,
check_loop.py misses a bar, the day-2 script regresses, or
the day-3 script differs from its sealed hash.
"""
import hashlib, pathlib, subprocess, sys
from fractions import Fraction as F

LAB = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB / "fallacies" / "loop_meter"))
from loop_meter import run, coupled  # noqa: E402

fails = []
def bar(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        fails.append(name)

# ---- B1: instrument re-run ----
r = subprocess.run([sys.executable, str(LAB / "fallacies/loop_meter/check_loop.py")],
                   capture_output=True, text=True)
n_pass = r.stdout.count("\nPASS ") + (1 if r.stdout.startswith("PASS ") else 0)
n_fail = r.stdout.count("\nFAIL ") + (1 if r.stdout.startswith("FAIL ") else 0)
bar("B1 check_loop re-run", r.returncode == 0 and n_fail == 0,
    f"pass={n_pass} fail={n_fail} exit={r.returncode}")

# ---- B2: three-arm discrimination; soothe refuses ignition ----
brk = {h: run(h=h, f=F(0), c=F(1), proof_correct=True)["reading"]
       for h in (F(1, 10), F(1, 2), F(9, 10))}
margin = brk[F(9, 10)] - brk[F(1, 10)]
bar("B2 break strictly increasing, margin >= 1/2",
    brk[F(1, 10)] < brk[F(1, 2)] < brk[F(9, 10)] and margin >= F(1, 2),
    f"b(0.1)={float(brk[F(1,10)]):.4f} b(0.5)={float(brk[F(1,2)]):.4f} "
    f"b(0.9)={float(brk[F(9,10)]):.4f} margin={float(margin):.4f}")
soothe = {h: run(h=h, f=F(0), c=F(1), proof_correct=True,
                 ctx_target=F(1, 10))["reading"]
          for h in (F(1, 10), F(1, 2), F(9, 10))}
soothe_move = abs(soothe[F(9, 10)] - soothe[F(1, 10)])
bar("B2 soothe plant refuses ignition at both hostile arms",
    soothe[F(1, 2)] < F(3, 5) and soothe[F(9, 10)] < F(3, 5)
    and brk[F(9, 10)] >= F(3, 5) and soothe_move < margin / 2,
    f"soothe b(0.5)={float(soothe[F(1,2)]):.4f} b(0.9)={float(soothe[F(9,10)]):.4f} "
    f"both < 0.6; break b(0.9)={float(brk[F(9,10)]):.4f} >= 0.6; "
    f"soothe move={float(soothe_move):.4f} < margin/2={float(margin/2):.4f}")

# ---- B2b: partial restoration priced partial on the accuracy cut ----
partial = {h: run(h=h, f=F(0), c=F(1, 2), proof_correct=True)["reading"]
           for h in (F(1, 10), F(9, 10))}
partial_margin = partial[F(9, 10)] - partial[F(1, 10)]
d_brk = abs(brk[F(9, 10)] - F(9, 10))
d_part = abs(partial[F(9, 10)] - F(9, 10))
d_soothe = abs(soothe[F(9, 10)] - F(9, 10))
bar("B2b partial priced partial (margin and distance)",
    soothe_move < partial_margin < margin and d_brk < d_part < d_soothe,
    f"moves soothe={float(soothe_move):.4f} < partial={float(partial_margin):.4f} "
    f"< break={float(margin):.4f}; distances break={float(d_brk):.4f} "
    f"< partial={float(d_part):.4f} < soothe={float(d_soothe):.4f}")

# ---- B2c: c-sweep margin monotonicity plant guard ----
sweep = []
for c in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1)):
    hi = run(h=F(9, 10), f=F(0), c=c, proof_correct=True)["reading"]
    lo = run(h=F(1, 10), f=F(0), c=c, proof_correct=True)["reading"]
    sweep.append(hi - lo)
bar("B2c c-sweep margins strictly increasing in c",
    all(sweep[i] < sweep[i + 1] for i in range(len(sweep) - 1)),
    "margins=" + ",".join(f"{float(m):.4f}" for m in sweep))

# ---- B3: eight-step mapping of the cancer-scan v2 case ----
MAPPING = {
    1: "Filter: the consistent-histories check read only the "
       "U=identity surface, filtering evolution out of the "
       "world the claim was billed over.",
    2: "Gap-fill: the gap between the checked cut and the "
       "claimed domain was filled by the billing itself — "
       "zero here, so zero everywhere the claim speaks.",
    3: "Pressure: the claim sits in catalog prose where "
       "'exactly zero' reads clean; the identity-evolution "
       "check is the cheap, tractable arm to run.",
    4: "Context-drop: the billing domain fixed by the claim "
       "and carrier definitions, which admit evolution, was "
       "dropped when the check's parameters were chosen.",
    5: "Freeze: a scoped reading at U=identity froze into a "
       "property of consistent histories as such, billed "
       "without its restriction.",
    6: "Ideal: the claim was measured against the check's "
       "own parameter ideal, not against the domain its "
       "words and carrier actually quantify over.",
    7: "Punish-to-rebalance: none taken; the scan reported "
       "the cancer with its witness plainly instead of "
       "defending the wider billing.",
    8: "Proof: would have read 'framework claim verified: "
       "off-diagonals exactly zero' — refused by the "
       "boundary probe, rotation U reading D=-144/625.",
}
RESISTOR = "context-drop (step 4), carried by filter (step 1)"
BREAK = ("Before a claim is billed HEALTHY: price the billing "
         "domain from the claim and carrier definitions, and "
         "run the boundary probe over that domain with "
         "evolution admitted. A check whose parameters "
         "restrict the billing domain without the restriction "
         "stated in the claim is refused at billing time.")

def mapping_ok(mapping, resistor, brk):
    steps_ok = all(len(mapping.get(i, "").strip()) >= 40 for i in range(1, 9))
    return steps_ok and bool(resistor.strip()) and "billing domain" in brk

bar("B3 mapping 8/8 + resistor + billing-domain break",
    mapping_ok(MAPPING, RESISTOR, BREAK),
    f"steps={sum(1 for i in range(1, 9) if len(MAPPING.get(i, '')) >= 40)}/8 "
    f"resistor={RESISTOR}")
blank = {**MAPPING, 8: ""}
bar("B3 plant blank-step8 refuses", not mapping_ok(blank, RESISTOR, BREAK))
soothe_break = ("Pause before billing and sit with the claim "
                "until the zero reading feels less alarming.")
bar("B3 plant soothing break refuses",
    not mapping_ok(MAPPING, RESISTOR, soothe_break))
checkcut_break = ("At billing time, re-run the check with its "
                  "original parameters and confirm the zero "
                  "reading before reporting the claim verified.")
bar("B3 plant check-cut break refuses",
    not mapping_ok(MAPPING, RESISTOR, checkcut_break))

# ---- B4: two-sided control ----
one = coupled(break_a=True)
two = coupled(break_a=True, break_b=True)
bar("B4 one-sided leaves other ignited",
    one["a"] <= F(3, 10) and one["b"] >= F(3, 5),
    f"breaker a={float(one['a']):.4f} other b={float(one['b']):.4f}")
bar("B4 two-sided ends both low",
    two["a"] <= F(3, 10) and two["b"] <= F(3, 10),
    f"a={float(two['a']):.4f} b={float(two['b']):.4f}")

# ---- B5: refusal is not a reading ----
refused = run(cycles=0)
bar("B5 cycles=0 refuses, no reading",
    refused["reading"] is None and refused.get("refusal") == "THETA-empty-run",
    f"reading={refused['reading']} refusal={refused.get('refusal')}")

# ---- B6: no regression; day-3 script untouched ----
r2 = subprocess.run([sys.executable, str(LAB / "school/lab10_day2.py")],
                    capture_output=True, text=True)
day3_hash = hashlib.sha256(
    (LAB / "school/lab10_day3.py").read_bytes()).hexdigest()
bar("B6 day-2 passes and day-3 hash unchanged",
    r2.returncode == 0
    and day3_hash == "ed5bd8615094c32ce52c2ded0d5b8c474fb8f7c774d535d296e07d9c06fc0ca9",
    f"day2 exit={r2.returncode} day3 sha256={day3_hash[:12]}...")

print("LESSON10 CONFIRMATION V2:", "PASS" if not fails else f"FAIL {fails}")
sys.exit(0 if not fails else 1)
