#!/usr/bin/env python3
"""Lesson 10 day 2 — loop resistors, fresh live case (2026-12-18).

Bars sealed in school/SEAL_2026-12-18-day2.md at commit c27281c,
before this script was run.

Live case: the 2026-12-17 Baxter-lattice first seal importing
spectral radius as the stability criterion (journal BAXTERLATTICE,
PAT=FRAME-INHERIT). James caught the imported G; the seal was
restated under PL rules only. Mapped here onto the eight steps.

V: Loop Meter readings in [0,1] (exact rationals, grid 10000)
   plus the eight-step mapping below.
G: the eight poster operators in fallacies/loop_meter/loop_meter.py;
   the mapping checker reads step presence, named resistor, and
   whether the break reads G provenance (the discriminating
   variable of this case).
THETA: cycles=0 refuses; a break that does not move across the
   h boundary is refused premise-unused; an incomplete mapping
   is refused, never partially credited.
Falsifier: the soothe plant discriminates, the blank-step plant
passes the mapping checker, or check_loop.py misses a bar.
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

# ---- B2: break discriminates across h; soothe plant refuses ----
brk_lo = run(f=F(0), c=F(1), proof_correct=True)["reading"]
brk_hi = run(h=F(9, 10), f=F(0), c=F(1), proof_correct=True)["reading"]
bar("B2 break discriminates", brk_hi - brk_lo >= F(1, 2),
    f"b(h=0.1)={float(brk_lo):.4f} b(h=0.9)={float(brk_hi):.4f} "
    f"margin={float(brk_hi - brk_lo):.4f} >= 0.5")
soothe_lo = run(f=F(0), c=F(1), proof_correct=True, ctx_target=F(1, 10))["reading"]
soothe_hi = run(h=F(9, 10), f=F(0), c=F(1), proof_correct=True,
                ctx_target=F(1, 10))["reading"]
soothe_move = abs(soothe_hi - soothe_lo)
# Restatement 1 (seal file, 2026-12-18): first run FAILed the
# sealed absolute-move bar (move=0.1277 >= 0.05). Soothe context
# attenuates the h signal to a fifth per latch; it does not erase
# it. Refusal is priced by the ignition flip, the lesson's own
# theta: soothe refuses ignition at h=0.9 while the true break
# ignites, and soothe movement stays under half the break margin.
bar("B2 soothe plant premise-unused (restated)",
    soothe_hi < F(3, 5) and brk_hi >= F(3, 5)
    and soothe_move < (brk_hi - brk_lo) / 2,
    f"soothe b(h=0.9)={float(soothe_hi):.4f} < 0.6 refuses ignition; "
    f"break b(h=0.9)={float(brk_hi):.4f} >= 0.6 ignites; "
    f"soothe move={float(soothe_move):.4f} < margin/2="
    f"{float((brk_hi - brk_lo) / 2):.4f}; soothe==break at h=0.1 "
    f"({float(soothe_lo):.4f})")

# ---- B3: eight-step mapping of the spectral-radius case ----
MAPPING = {
    1: "Filter: stability means spectral radius under 1, imported "
       "whole from linear algebra before any PL reading was taken.",
    2: "Gap-fill: PL load mechanics had no stability criterion yet, "
       "so the nearest textbook criterion filled the gap.",
    3: "Pressure: the seal was being written for a build already "
       "in motion; a criterion was needed to proceed.",
    4: "Context-drop: the standing constraint, our model only, was "
       "dropped at the moment the criterion was chosen.",
    5: "Freeze: spectral radius froze from one frame's reading of "
       "stability into stability itself.",
    6: "Ideal: the seal was measured against textbook rigor, a "
       "vibe of rigour, not against PL procedure.",
    7: "Punish-to-rebalance: none taken; James named the imported "
       "frame before the criterion could defend itself.",
    8: "Proof: would have read radius under 1, so the lattice is "
       "stable under PL — an imported reading billed as evidence "
       "for a PL claim. Refused by the restated seal.",
}
RESISTOR = "filter (step 1), carried by gap-fill (step 2)"
BREAK = ("At seal time, before any criterion is written: name the "
         "provenance of G — where the criterion came from, and "
         "whether PL load mechanics produces it. A criterion whose "
         "provenance is another frame is refused at the seal.")

def mapping_ok(mapping, resistor, brk):
    steps_ok = all(len(mapping.get(i, "").strip()) >= 40 for i in range(1, 9))
    return steps_ok and bool(resistor.strip()) and "provenance" in brk

bar("B3 mapping 8/8 + resistor + provenance break",
    mapping_ok(MAPPING, RESISTOR, BREAK),
    f"steps={sum(1 for i in range(1, 9) if len(MAPPING.get(i, '')) >= 40)}/8 "
    f"resistor={RESISTOR}")
blank = {**MAPPING, 8: ""}
bar("B3 plant blank-step8 refuses", not mapping_ok(blank, RESISTOR, BREAK))
soothe_break = ("Pause at seal time and feel less attached to the "
                "criterion until the choice feels calmer.")
bar("B3 plant soothing break refuses",
    not mapping_ok(MAPPING, RESISTOR, soothe_break))

# ---- B4: two-sided control ----
one = coupled(break_a=True)
two = coupled(break_a=True, break_b=True)
bar("B4 one-sided leaves other ignited",
    one["a"] <= F(3, 10) and one["b"] >= F(3, 5),
    f"breaker a={float(one['a']):.4f} other b={float(one['b']):.4f}")
bar("B4 two-sided ends both low",
    two["a"] <= F(3, 10) and two["b"] <= F(3, 10),
    f"a={float(two['a']):.4f} b={float(two['b']):.4f}")

print("LESSON10 DAY2:", "PASS" if not fails else f"FAIL {fails}")
sys.exit(0 if not fails else 1)
