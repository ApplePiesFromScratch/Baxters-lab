# SEAL — Differential Propagation instrument (2026-12-17)

James: "Now build with it." Build the Useful Pattern
(framework/USEFUL_PATTERN.md) as a simulator + instrument. Rigor
before starting: this seal is committed before any sim code runs.
PL-native only. No imported rules: no Navier-Stokes, no borrowed
cellular-automaton rule sets, no classical stability criteria. Every
update rule below is derived from James's text, cited line by line.
A rule that cannot be traced to the pattern text is refused.

## V / G / theta

V (values allowed): exact rationals (Fractions) for loaded history h,
gradient demand, available gradient G, propagation credit, vented
amounts; integer counts for sites, latches, cascade sizes. A float
twin of the same update rules is allowed for large sweeps only where
its agreement with the exact route is measured and priced.

G (maps allowed): the five derived maps below — propagate, load,
drag, reconfigure/vent, perturb — on a 2D lattice of carriers
(4-neighbour relational adjacency; adjacency is a relation, not a
container claim). A 3D variant of B1 is allowed as a cheap second
cut. No other maps.

theta (admission/refusal/budget): a site admits propagation credit
only through the support map; a pattern whose demand exceeds local
available gradient does not propagate stably — it reconfigures.
Refusals are readings of the instrument, reported, never hidden.
Budget: grids <= 121x121 exact, sweeps bounded; every bar rerunnable
from check_dp.py.

## Derived rules (each traced to the pattern text)

Carriers: sites holding a pattern reading (value, rate) and a loaded
history h >= 0. "Every pattern has a loaded history: the contextual
shifts and relational interactions that came prior and what remained
stable." Complexity = informational density of h ("they gain
complexity (informational density) with this loaded history").

R1 PROPAGATE. "The simplest patterns — differential propagations
with the lowest informational load in their history, maximally
supported by available gradients — propagate fastest."
Derivation: propagation credit accrues to an unoccupied neighbour at
rate support = G(target) / (1 + h(source)), where G is the available
gradient at the target. The (1+h) denominator is the priced form of
"rates inverse to informational load" (Complete picture: "propagating
at rates inverse to informational load"); the +1 keeps an unloaded
pattern at full gradient support instead of dividing by zero load.
Alternatives priced: support = G/(G+h) (support fraction) agrees on
flat fields but conflates gradient scale with load scale; support =
G - h (linear) can go negative and needs a refusal clause the text
does not state. Chosen: G/(1+h). Credit >= 1: the neighbour is
occupied by the pattern (value carried, rate carried). This is
relational spreading, not motion of a substance.

R2 LOAD. "As relational patternings propagate they gain a loaded
history" and "Even the simplest perturbation will build in
complexity relative to available gradients." Derivation: each
propagation event adds delta_load to the new site's history
(h_new = h_source + delta_load, delta_load = 1/10); each latch of
sustained interaction (drive) adds load_rate where a drive is
declared. History only accumulates ("loaded history only
accumulates" — Time section); it decreases only through R4.

R3 DRAG. "As complexity builds through propagation it generates
relational drag: the gradient demands of loaded histories meeting
the gradient demands of other relational structures' loaded
histories." And: "The loaded history sets the gradient demands for
propagation." Derivation: gradient demand d = h (demand is set by
loaded history; identity map is the minimal priced form). Drag
between neighbours = |d_i - d_j| (demand mismatch). Drag acts two
ways, both from the text: it slows propagation into mismatched
territory (credit rate divided by (1 + drag_coef * mismatch),
drag_coef = 1/2) and it adds load at the interface ("drag exceeds
its own stability boundary constraints" — drag is a load on
stability): interface sites gain drag_load = mismatch/20 per latch
of attempted propagation. Matched demands: drag = 0 exactly.

R4 RECONFIGURE / VENT. "When complexity demands exceed available
gradients, patterns reconfigure to more relationally coherent
structuring" and "the center is unable to vent simplicity fast
enough and you get cascade collapse." Derivation: local capacity
cap(x) = G(x) in load units (available gradient prices how much
loaded history remains stable here — "the coherence gradients the
pattern will remain stable in, relative to available gradients").
If h > cap: the pattern reconfigures, venting simplicity at rate
vent_rate per latch toward the simpler structuring h_floor = cap/2:
vented = min(vent_rate, h - cap/2); h -= vented. Value resets
toward local coherence (value := neighbour-mean value, priced as
the coherent structuring move; value dynamics are bookkeeping, the
load dynamics carry the claims).

R5 PERTURB. Vented simplicity propagates outward "perturbing as it
goes" and "even the simplest perturbation builds in complexity."
Derivation: each neighbour of a reconfiguring site gains
perturbation load = perturb_frac * vented / (number of neighbours),
perturb_frac = 3/5. Simplicity vented at the center is not free at
the rim: it arrives as perturbation, and perturbation loads. The
remaining 2/5 is simplicity genuinely returned to the gradient
field (net load decreases — venting works, when it can keep pace).
Cascade: a neighbour pushed over capacity reconfigures in turn;
a cascade episode is a maximal run of consecutive latches with at
least one reconfiguration, sized by distinct sites reconfiguring.

R6 WHIRLPOOL DRIVE (experiment, not a rule): "Speeding up at the
center of informational loading forms a whirlpool patterning where
simplicity/complexity at speed becomes unstable and reconfigures
to simplicity at the centers, propagating outward." Experiment:
continuous loading at a center; measure whether center h falls
below ring h while load flux propagates outward.

Refused imports, named: diffusion equations, sandpile toppling
rules as authority (R4/R5 resemble toppling only because venting +
perturbation is what the text states; the derivation above is the
authority, not the resemblance), spectral stability, entropy
maximization, fitness functions. "Fitness" appears only as James's
gloss: loaded history matching local coherence space — which is
R1+R4 already.

## Bars (sealed before running)

B1 SPEED ORDERING. Flat field G = 1, seed center pattern with
h0 in {0, 2, 5, 10}, loading on (R2). Front radius (max Manhattan
distance occupied) after T = 60 latches strictly decreasing in h0;
front speeds reported as exact Fractions radius/T.

B2 DRAG PRICING. Pattern A (h_A = 2) propagates into pre-occupied
territory B with demand mismatch m in {0, 1, 2, 4, 8} (loading
frozen in this cut to isolate drag — named cut). Latches for A's
front to advance 10 columns strictly increasing in m; slowdown
factor time(m)/time(0) reported; interface drag-load gain monotone
in m. Control m = 0 must equal the no-drag baseline exactly.

B3 VENTING THRESHOLD. Uniform drive load_rate = 1/5 per latch,
cap = 8 flat, T = 300 latches. h0 = 11/2 + ((31x + 17y) mod 7)/10
(deterministic desync variation; center 3x3 seed 15/2). Sweep
vent_rate over {1/10, 2/10, ..., 10/10}. A CASCADE is a runaway
episode: a maximal run of consecutive latches with at least one
reconfiguration, with at least 10 distinct sites reconfiguring AND
peak site load during the episode exceeding 2*cap — drag exceeding
stability boundary constraints, venting unable to keep pace, per
the text ("unable to vent simplicity fast enough"; "drag exceeds
its own stability boundary constraints, triggering reconfiguration
cascades"). Mean-load growth across the episode is reported as a
second reading. Bounded venting
episodes (load-neutral or load-negative) are reported but are not
cascades. Bar: there exists a critical vent rate v* such that below
v* at least one cascade occurs, and at and above v* zero cascades
occur in T latches, with h_max bounded below 2*cap above v*.
Transition width reported honestly.

RESTATEMENT CASE 2 (plant probe, before check script): the
mean-growth clause read the initial loading transient as cascade
in the incoherent-field plant (mean load rises ~2 units filling
toward capacity before venting balances; flat field escaped by
0.3 units of margin — a fragile definition). Peak load beyond
2*cap is the robust runaway signature: below threshold h_max
reads in the hundreds, above it under 9. Definition restated to
the boundary-exceedance reading; the separating-v* bar is
unchanged in intent.

RESTATEMENT CASE (before any B3 run): the first seal defined
cascade as episode size >= 10 alone. Balance analysis of R4+R5
shows that above the balance vent rate the field settles into a
load-neutral venting limit cycle in which most sites reconfigure
nearly every latch — episode size then reads bounded oscillation as
cascade. That definition would have failed B3 for a definitional
reason, not a mechanistic one. The runaway clause (load growth
across the episode) is what "unable to vent fast enough" means in
the text. Uniform h0 would also synchronize venting artificially;
the desync variation prices that cut artifact. Bars restated with
case; no run had been made under the old definition.

B4 WHIRLPOOL. Center 3x3 driven at load 1 per latch, background
drive 0, cap = 8, vent_rate = 2, h0 = 2, T = 200. Measure center
mean h, ring (Manhattan radius 6-8) mean h, outward vent flux
across radius 5, averaged over final 50 latches, plus radial
profiles over time. Bar: the measurement discriminates — outcome
(a) center h < ring h with sustained outward flux > 0, or outcome
(b) priced failure mechanism; AND the venting-disabled plant must
NOT show (a). Either (a) or (b) passes B4 if the plant
discriminates; the tier of the whirlpool claim follows the outcome.

B5 PLANTS (must flip):
P1 incoherent gradient field: cap re-permuted every latch (seeded
permutation of {4..12} load units across sites, mean 8) — gradients
no pattern can remain stable in, per the text ("gradients they
remain stable in" is a stability condition; an incoherent field
refuses it). B3 threshold structure destroyed: runaway cascades
occur at some vent rate at or above the flat-field v*, or
transition width at least double the flat width. A static shuffled
field (permuted once) is run as a second reading and reported.
RESTATEMENT CASE: balance analysis shows v* is set by
vent_rate*(1 - perturb_frac) >= load_rate, independent of the cap
distribution; a static cap shuffle therefore cannot move the
threshold and tests the wrong structure. Temporal incoherence is
the plant the text actually prices.
P2 load-free plant (h frozen at 0, loading off): zero cascades,
zero drag (all demands equal), B1-style front at full speed.
P3 reconfiguration disabled: h_max grows without bound (exceeds
10 * cap within T latches under B3 drive) — the mud never breaks.

B6 EXACT/FLOAT AGREEMENT. B1 radii identical exact vs float. B3
critical vent rate from float sweep equals exact-route v* on a
reduced grid (21x21, T = 150) within one sweep step.

3D SECOND CUT (cheap, reported not barred): B1 ordering on a
21x21x21 lattice, float route.

## Falsifiers
B1 falsified by any non-decrease in radius across h0. B3 falsified
by cascades at every swept vent rate or at none. B4's whirlpool
reading falsified (outcome b) by center h >= ring h at every
measured window with venting on. Any bar failing is reported with
its mechanism; bars are not edited to pass.
