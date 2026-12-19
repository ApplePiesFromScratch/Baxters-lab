#!/usr/bin/env python3
"""Lesson 10 confirmation day — loop resistors (2026-12-19).

Bars sealed in school/SEAL_2026-12-19-lesson10-confirmation.md
on the evening of 2026-12-18, before this script was run. The
first run of this script is the confirmation reading: clean
first run closes Lesson 10 on the exercise cut; any miss keeps
PARTIAL CLOSURE with the miss in the record.

Fresh live case: the 2026-12-18 podcasts-page refresh — 22
episodes verified current on the builder cut while the public
link still served the previous build until re-shared.

V: Loop Meter readings in [0,1] (exact rationals, grid 10000)
   plus the eight-step mapping below.
G: the eight poster operators in fallacies/loop_meter/loop_meter.py;
   the mapping checker reads step presence, named resistor, and
   whether the break reads the public cut (the discriminating
   variable of this case).
THETA: cycles=0 refuses; a break that does not move across the
   h boundary is refused premise-unused; an incomplete mapping
   is refused, never partially credited.
Falsifier: the soothe plant ignites at a hostile arm, the
partial plant reads at a pole, a mapping plant passes,
check_loop.py misses a bar, or the day-2 script regresses.
"""
import pathlib, subprocess, sys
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

# ---- B2b: partial-restoration plant reads strictly between poles ----
partial_hi = run(h=F(9, 10), f=F(0), c=F(1, 2), proof_correct=True)["reading"]
bar("B2b partial restoration priced as partial",
    soothe[F(9, 10)] < partial_hi < brk[F(9, 10)],
    f"soothe={float(soothe[F(9,10)]):.4f} < partial(c=1/2)={float(partial_hi):.4f} "
    f"< break={float(brk[F(9,10)]):.4f}")

# ---- B3: eight-step mapping of the podcasts-page case ----
MAPPING = {
    1: "Filter: 'page refreshed' was read off the builder's own "
       "verification, which filters the world to what the build "
       "produced, not what a visitor receives.",
    2: "Gap-fill: the gap between build state and public state "
       "was filled by assumption — refreshed here, so refreshed "
       "everywhere — until the re-share step was named.",
    3: "Pressure: six new episodes landed the same day; the "
       "refresh had to report current before the evening, and "
       "the report's deadline favoured the cut already read.",
    4: "Context-drop: the standing constraint that a sandbox or "
       "builder reading is not the user's reading was dropped "
       "at the moment 'refreshed' was first phrased.",
    5: "Freeze: '22 episodes current' froze from a builder-cut "
       "reading into a property of the page itself, public "
       "link included.",
    6: "Ideal: the refresh was measured against the build "
       "manifest, a tidy internal ideal, not against the "
       "public page a listener actually opens.",
    7: "Punish-to-rebalance: none taken; the delivery named the "
       "re-share tap plainly instead of defending the stronger "
       "claim.",
    8: "Proof: would have read 'page refreshed and verified', "
       "so listeners see today's episodes — a builder reading "
       "billed as public evidence. Refused by naming the tap.",
}
RESISTOR = "context-drop (step 4), carried by filter (step 1)"
BREAK = ("At delivery time, before 'refreshed' is reported: read "
         "the public cut — fetch what the shared public link "
         "serves and name the re-share state. A refresh claim "
         "whose public cut was not read is refused at delivery.")

def mapping_ok(mapping, resistor, brk):
    steps_ok = all(len(mapping.get(i, "").strip()) >= 40 for i in range(1, 9))
    return steps_ok and bool(resistor.strip()) and "public" in brk

bar("B3 mapping 8/8 + resistor + public-cut break",
    mapping_ok(MAPPING, RESISTOR, BREAK),
    f"steps={sum(1 for i in range(1, 9) if len(MAPPING.get(i, '')) >= 40)}/8 "
    f"resistor={RESISTOR}")
blank = {**MAPPING, 8: ""}
bar("B3 plant blank-step8 refuses", not mapping_ok(blank, RESISTOR, BREAK))
soothe_break = ("Pause before reporting and feel less attached "
                "to the refresh claim until it feels calmer.")
bar("B3 plant soothing break refuses",
    not mapping_ok(MAPPING, RESISTOR, soothe_break))
builder_break = ("At delivery time, re-check the build log and "
                 "the manifest counts before reporting refreshed.")
bar("B3 plant builder-cut break refuses",
    not mapping_ok(MAPPING, RESISTOR, builder_break))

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

# ---- B6: no regression on day 2 ----
r2 = subprocess.run([sys.executable, str(LAB / "school/lab10_day2.py")],
                    capture_output=True, text=True)
bar("B6 day-2 script still passes its bars", r2.returncode == 0,
    f"exit={r2.returncode}")

print("LESSON10 CONFIRMATION:", "PASS" if not fails else f"FAIL {fails}")
sys.exit(0 if not fails else 1)
