# Loop Meter — seal (written before the official run, 2026-12-17)

Source: James's ten loop posters (2026-12-17), the 8-step loop:
1 pick a filter · 2 fill the gaps · 3 a change under pressure (real cause) ·
4 drop the context · 5 freeze into a label · 6 compare to an ideal ·
7 punish to rebalance · 8 treat the result as proof ("my actions made the
evidence"). Break point: pause, name the filter, restore context, ask one
check question. James asked for the resistors behind the file; this
instrument prices each resistor's load and the break point's effect.

Exploration note: two exploratory models in /tmp (not sealed) found and
fixed three mechanism errors before this seal — belief must read the
processed reading, not the raw signal; gap-fill must read ambiguity of a
real signal (zero at s=0); true hostility h must enter the signal or the
discrimination bar cannot be read. Bars below are sealed before the
official run; exploration numbers are not evidence.

## Frame

- V: exact rationals on a declared grid — state snapped to denominator
  ≤10000 each latch (limit_denominator), all readings in [0,1]. A float
  twin is the second route (B12).
- G: the eight poster operators, in order, per latch (cycle):
  signal s = clamp(h + delta_t + attr·d_ev); R1 filter r = s + f(b−s);
  R2 gap r += g·u·(1−r), u = 4s(1−s) (ambiguity: 0 at certainty, max at
  1/2 — shape derived, not fitted); R4 context r −= cw·c·(r−h);
  R5 freeze L = max(L,r) (off: max(r, 4L/5)); R6 hurt = max(0, L−tol)·3/4;
  R7 punish a = p·hurt, d ← 19d/20 + a(1−d); R8 proof: d_ev = d, or 0 when
  attribution corrected (own distance excluded from evidence).
  Belief b ← b + (r−b)/2. Delta schedule (sealed):
  [+1/10, +1/5, −1/10, 0, +3/20, −1/5, +1/10, 0] repeating.
- θ: cycles = 16 unless a bar names its cut; cycles = 0 is a refusal
  (no reading), never a pass. Ignition threshold 3/5. Default params:
  h=1/10, f=g=p=1/2, cw=4/5, c=0, freeze on, tol=0, attr=3/5, b0=3/10.

Signs derived: filter pulls reading toward belief (r−s has sign of b−s);
context pulls reading toward true cause h (sign of h−r); distance grows
only through punish action; own distance raises next signal only when
attribution is uncorrected.

## Bars (each with its falsifier and plant)

- B1 manufactured proof: full loop, h=1/10 → final b ≥ 4/5.
  Falsifier: b < 4/5. Plants: punish p=0 flips; context c=1 flips.
- B2 poster break: f=0, c=1, proof corrected → final b ≤ 1/5.
  Falsifier: b > 1/5. Plant: c=0 (context dropped again) flips.
- B3 discrimination: h=9/10, poster break → final b ≥ 3/5 (the break does
  not acquit real hostility). Falsifier: b < 3/5. Plant: soothe-context
  (context pulls toward 1/10 regardless of h) flips.
- B4 load-bearing four: single-resistor loads on final b (full minus
  ablated) for R2 gap, R4 context, R7 punish, R8 proof each ≥ 1/10.
  Conjunctive: minimum reported. Falsifier: any load < 1/10.
- B5 filter load: strong-prior cut b0=3/5, f=1/2 vs f=0 → load ≥ 1/20.
- B6 freeze persistence: benign-stretch cut (proof corrected, last 4
  deltas −1/5) → L_freeze − L_momentary ≥ 1/5. Plant: momentary in both
  arms → diff 0, flips.
- B7 ideal load: tol=1/4 cuts total punish output (Σa) by ≥ 1/4 relative
  to tol=0. Falsifier: relative cut < 1/4.
- B8 coupled pair (Alex/Sam cut): B8a max cycles-to-3/5 coupled ≤ single;
  B8b one-sided break asymmetry: breaker final b ≤ 2/5 and other ≥ 3/5;
  B8c two-sided break: both ≤ 2/5. Plant: coupling=0 flips B8a.
- B9 group spread: B9a recruited node (b0=3/10, boost 3/10, f=g=1/2)
  cycles-to-3/5 ≤ mild node (b0=1/10, f=g=1/4) cycles − 4; B9b recruited
  + shared context (c=1, proof corrected, f=0) final b < 3/5.
  Plants: recruit-off flips B9a; c=0 flips B9b.
- B10 boundaries and books: zero-event cut (h=0, deltas 0, b0=0) → b stays
  exactly 0; saturation cut (h=1, deltas 0) → b ≥ 99/100 by cycle 16 with
  monotone approach; every latch state in [0,1] (witnessed latch count
  reported); cycles=0 → THETA refusal.
  Restated 2026-12-17 after first official run: the sealed wording said
  b = 1 exactly; the run read b = 3963/3991 ≈ 0.993. Case that moved it:
  the belief update halves the gap each latch, so equality is unreachable
  in finite cycles — the bar misnamed an approach as an equality. The
  restated bar reads the approach (≥99/100, monotone), which is the
  quantity the boundary probe can decide. First-run FAIL stands in the
  record; no other bar moved.
- B11 premise use: context operator flips across the h boundary — same
  r2 input, r_ctx(h=9/10) − r_ctx(h=1/10) ≥ 1/2; soothe plant diff = 0 →
  refused premise-unused. Gap operator flips across the s boundary —
  gap contribution at s=1/2 exceeds s=0 by ≥ 1/10 at fixed b; decorative
  plant (gap reads b only) diff = 0 → refused.
- B12 two routes: float twin agrees with exact-grid run within 1/100 on
  final b for full-loop and poster-break cuts.

Tiers: B1–B12 are FORCED-on-cut if the check passes with plants flipping
(the cut is this model, these params — not a claim about any real couple).
Whether real loops carry these loads is EMPIRICAL/OPEN: James's reading
and real cases decide. The resistor analogy: mapping = each poster step
drops voltage (reading fidelity) across the loop; breaking point =
resistors don't manufacture current, but step 7–8 manufacture evidence —
the loop has gain, a resistor network alone does not; preserved
distinction = each step's toll is itemised and removable one at a time.
