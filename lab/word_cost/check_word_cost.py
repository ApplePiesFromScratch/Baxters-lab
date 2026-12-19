#!/usr/bin/env python3
"""Plants for the word-cost meter. Every plant must flip its bar.

Sealed before run (2026-12-17): bars B1..B6.
  B1 unpriced grant flags: "Fire burns by its nature." -> REFUSED W-PROMOTE
  B2 costed use passes: nature named with procedure+cost -> PASS
  B3 mention is not use: quoted 'nature' only -> THETA-vacuous
  B4 bare boundary flags: "The boundary is sharp." -> REFUSED
  B5 promotion named is promotion paid: a sentence naming the output
     promoted to a primitive -> no W-PROMOTE flag
  B6 vacuous text never passes: no target words -> THETA-vacuous
  B7 cousin counts: "Taxonomy is intrinsic to the species." -> REFUSED
  B8 two-route: core count separates James's five from cousins
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from word_cost import verdict, meter_text

fails = []

def bar(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not cond:
        fails.append(name)

# B1
v, flags, *_ = verdict("Fire burns cotton by its nature and always will.")
bar("B1 unpriced nature grant flags", v == "REFUSED" and
    any(r == "W-PROMOTE" for r, _, _ in flags), f"{v} {flags}")

# B2
v, flags, n, uses, core, costed = verdict(
    "By nature here I mean the measured regularity under stated conditions. "
    "The word freezes a rate into a thing, and that freezing is the cost "
    "this sentence pays openly.")
bar("B2 costed nature passes", v == "PASS" and uses >= 1, f"{v} uses={uses} {flags}")

# B3
v, *_ = verdict('He wrote the word "nature" in the margin of the page.')
bar("B3 mention is not use", v == "THETA-vacuous", v)

# B4
v, flags, *_ = verdict("The boundary is sharp and the two kinds never mix.")
bar("B4 bare boundary flags", v == "REFUSED", f"{v} {flags}")

# B5
v, flags, *_ = verdict(
    "Fire burns by its nature, says the old text, and that sentence is "
    "exactly an output promoted to a primitive: the observed regularity "
    "was installed as a starting thing.")
bar("B5 promotion named is paid", not any(r == "W-PROMOTE" for r, _, _ in flags),
    f"{v} {flags}")

# B6
v, *_ = verdict("The cat sat on the mat and watched the rain fall down.")
bar("B6 vacuous never passes", v == "THETA-vacuous", v)

# B7
v, flags, *_ = verdict("Taxonomy is intrinsic to the species itself.")
bar("B7 cousin intrinsic flags", v == "REFUSED", f"{v} {flags}")

# B8
flags, n, uses, core, costed = meter_text(
    "The trait was measured under stated conditions, so its cost is paid. "
    "Essence, by contrast, arrived unpriced in the next claim.")
bar("B8 core/cousin split counted", core == 1 and uses >= 2,
    f"core={core} uses={uses}")

print()
if fails:
    print(f"CHECK FAIL: {fails}")
    sys.exit(1)
print("CHECK PASS: 8/8 bars, plants flip both directions")
