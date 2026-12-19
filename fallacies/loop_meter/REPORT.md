# Loop Meter — report (2026-12-17)

James sent ten posters of one 8-step loop and asked for the resistors
behind the file. The prose answer named seven. This instrument prices
them: each poster step is an operator in an exact model, each bar was
sealed in SEAL.md before the official run, and every bar carries a plant
that must flip it. The check procedure is check_loop.py; it printed
29/29 bars PASS on both directory cuts (lab directory and /tmp), and
diff across those two cuts returned no differing lines. One bar failed on the first run and was restated with its case
(B10-saturation, below); the FAIL stands in the record.

## The circuit, priced

The full loop at true hostility h=0.1 ends at belief 0.858 in the frozen
label (B1, bar 0.8). The belief reading comes from run() in
loop_meter.py on the sealed cut: 16 cycles, exact rationals snapped to
the declared grid, float twin agreeing within 0.01 (B12). The other
person in this cut is benign; the proof the loop ends with was
manufactured inside the loop.

Resistor loads on final belief, each measured as full-loop belief minus
single-ablation belief on the sealed cut (B4, conjunctive minimum
0.323):

- R4 context-drop carries 0.646 — the largest load. Keeping context
  (c=1) alone holds belief at 0.212.
- R7 punish and R8 proof-attribution each carry 0.436. The equality is
  itself a reading: both cut the same channel, own distance entering
  the next signal as evidence. They differ on distance: with proof
  corrected, distance still stands at 0.82 while belief falls to 0.422 —
  the attribution break works without denying the distance exists.
- R2 gap-fill carries 0.323.
- R1 filter carries 0.061 on the strong-prior cut (B5, bar 0.05). The
  filter's load is real but small on final belief; its main work is
  early, pulling the first readings toward the prior.
- R5 freeze carries persistence, read on the benign-stretch cut (B6):
  after four benign cycles the frozen label stands at 0.644 against
  0.169 for the momentary label, a difference of 0.475 (bar 0.2).
- R6 ideal carries punish volume (B7): pricing the ideal with tolerance
  1/4 cuts total punish output from 4.838 to 3.182, a relative cut of
  0.342 (bar 0.25).

Step 3 of the posters, the change under pressure, is not a resistor in
the reader; it is the true cause h entering the signal. The instrument
keeps it on the world side of the cut, which is what lets the context
operator discriminate.

## The break point, priced

The poster break (name the filter f=0, restore context c=1, correct
attribution) ends at belief 0.139 against true hostility 0.1 (B2, bar
0.2). The same break at h=0.9 ends at 0.907 (B3, bar 0.6): the break
does not acquit real hostility, because restored context pulls the
reading toward the true cause in both directions. The soothe plant —
context pulling toward 0.1 regardless of h — ends at 0.267 under
hostility and flips B3, and its premise diff across the h boundary is
exactly 0 (B11), so the check refuses it as premise-unused. Context
that only soothes is a decorative operator; context that reads the
cause is the load-bearing one.

## Two loops and a group

Coupled pair (B8): coupled ignition takes 3 cycles against the single
loop's 4; the coupling=0 plant never ignites, flipping B8a. One-sided
break is asymmetric: the breaker ends at 0.227, the other at 0.863
(B8b). Two-sided break ends both at 0.206 (B8c). On this cut the
Alex/Sam poster's line is the measured one: the loop loses power when
both name their filter; one person breaking protects that person and
leaves the other's loop self-sustaining on its own manufactured
evidence.

Group spread (B9): a recruited node ignites in 2 cycles against a mild
node's 8 (bar: at least 4 faster); recruited plus shared context ends
at 0.216, under the 0.6 ignition bar. Context alone, even with
recruitment and exclusion standing, held belief at 0.212 in
exploration — on this cut the shared chat is the group fix's
load-bearing part, and side-recruitment matters through speed.

## Boundaries, plants, and the one restatement

Zero-event cut: belief stays exactly 0 over 16 witnessed latches.
Cycles=0 returns THETA-empty-run, a refusal with no reading. Every
latch asserts state in [0,1]; the full run witnessed 16 latches.
Plants flipped as sealed: punish=0 and context=1 flip B1; dropping
context flips B2; soothe flips B3 and B11; momentary-in-both-arms
flips B6; coupling=0 flips B8a; recruit-off and context-off flip B9.
The decorative gap plant (gap reads belief only) has premise diff
exactly 0 across the signal boundary and is refused (B11).

B10-saturation failed on the first official run: sealed as belief = 1
exactly, read 3963/3991 ≈ 0.993. The case that moved it: the belief
update halves the remaining gap each latch, so equality is unreachable
in finite cycles; the bar had misnamed an approach as an equality. The
restated bar reads the approach (≥0.99, monotone) and passes. No other
bar moved, and the first-run FAIL is recorded in SEAL.md.

## Tiers and what stays open

B1–B12 are FORCED-on-cut: decided by check_loop.py on the sealed model
cut, plants flipping, two arithmetic routes agreeing. The cut is a
model with stipulated parameters (f=g=p=1/2, attr=3/5, the sealed
delta schedule); the loads are readings of that model, not measurements
of any real couple. Whether real loops carry these loads in this order
is OPEN — real cases and James's reading decide, and the parameter
sweep that would price robustness across parameter cuts is the next
instrument, not yet built. The resistor analogy holds where each step
drops reading fidelity and each toll can be removed one at a time; it
breaks at steps 7–8, where the loop manufactures its own evidence —
a resistor network has no gain, this circuit does. The preserved
distinction is itemisation: every step's toll is named, priced, and
separately removable, which is what the posters teach and what the
meter now counts.

Files: SEAL.md (bars sealed before the run, restatement recorded),
loop_meter.py, check_loop.py (29/29 PASS, both directories),
chart.py, loop_chart.png.
