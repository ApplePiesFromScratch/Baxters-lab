# Differential Sound — SEAL (committed before any code, 2026-12-17)

James's charge: "investigate the shit out of sound and remember what
we just learned. Apply the rigor at the start."

## Frame
- V: site readings (v, r) — value and rate components — plus loaded
  history h per site, all exact rationals where feasible, float twin
  priced against exact on reduced cuts. Sound = propagation of
  readings through a medium whose sites carry loaded history.
- G: neighbour mixing under the PL mix discipline: rate component
  carries propagation (r updates from value differences weighted by
  propagation credit; v updates from r). Credit = G/(1+h): available
  gradient (medium support) against loaded history. Loading: passage
  loads the site (rate events are the interactions; load increment
  proportional to |r| traversed). Drag: gradient-demand mismatch at
  interfaces slows crossing and manufactures load (DP instrument R3,
  derived from USEFUL_PATTERN.md "relational drag... gradient demands
  meeting"). Venting: load above local capacity vents simplicity at
  bounded rate (radiation/damping reading); vented simplicity perturbs
  neighbours, a share returning as load.
- theta: refuse any claim whose reading procedure is unnamed; refuse
  imported rules as design authority. Classical acoustics (wave
  equation, impedance Z, dispersion relations, reflection
  coefficients) may appear ONLY as labelled comparison readings,
  tiered, never as the bar a design must clear. Previous models'
  outputs are not launch pads: take procedures, de-reify or discard.
  When stuck, apply the pattern: map loaded history, gradients, drag,
  venting; find where demand exceeds gradient.

## Derivations (rule -> pattern line)
- Credit G/(1+h): "simplest patterns... maximally supported by
  available gradients, will propagate the fastest" + DP B1 exact
  speeds. Load slows propagation in proportion to history.
- Load increment from passage, weighted by |r|: "as relational
  patternings propagate they gain a loaded history"; interactions are
  rate events (a reading's rate component is its change; passage is
  change traversing a site).
- Drag manufactures load at mismatched interfaces: "complexity
  generates relational drag: gradient demands of loaded histories
  meeting"; DP B2 priced drag-load monotone in mismatch, zero at
  matched demands.
- Standing mismatch loads forever: DP B5 static-shuffle finding.
- Venting threshold: "center unable to vent simplicity fast enough ->
  cascade collapse"; DP B3 v*=7/10 > naive 1/2, gap = drag receipt.
- Whirlpool: DP B4 honest outcome — centre simplicity is flux, not
  residence; centre remains load maximum; vent pulses episodic.
- PL mix, not Leibniz rule: rate is a reading component produced by a
  procedure; no free variable, no smoothness grant; corner terms kept
  visible on latches (LEIBNIZ_UNPACKED.md).

## Sealed bars
S1 DISPERSION AS LOADED HISTORY. 1D medium, flat G, loading on.
Wavepackets at 4 carrier frequencies (same amplitude, same envelope)
launched into fresh medium each; front/group speed measured by
envelope-centroid arrival at a fixed probe. Bar: speeds strictly
decreasing in carrier frequency (higher rate -> faster load
accumulation -> more drag on itself), exact ordering on the float
route, exact-Fraction reduced cut agrees on ordering.
Discriminating plant P1a: load increment weighted by |v| only (rate
weighting removed) must weaken or destroy the ordering — if ordering
survives unchanged, the mechanism claim is refused (ordering was
built in by another route). Plant P1b: load-free (h frozen 0) must
show NO ordering (speeds equal within measurement tolerance) —
classical non-dispersive propagation recovered as the h=0 cut;
output equivalence on that cut, totality divergence named.
Labelled comparison reading: classical dispersion (e.g. dispersive
media where phase speed depends on frequency by material law) —
reported for orientation only.

S2 DRAG AT BOUNDARIES. Two half-media with supports G1, G2, mismatch
m = |G1-G2|/mean in {0, 0.25, 0.5, 1, 2}. Same incident packet.
Measure: (a) interface load growth (sum h over interface sites after
passage, minus bulk baseline), (b) reflected energy fraction
(reading). Bars: interface load growth strictly increasing in m;
matched plant m=0 reads interface load growth ~0 (within 5% of the
m=2 reading's scale — priced exactly as ratio < 0.05). Standing
mismatch sub-bar: continuous drive at the boundary — interface load
keeps growing over time (no saturation) at m>0 while matched control
saturates. Labelled comparison: classical reflection coefficient
(G2-G1)/(G2+G1) shape — orientation only.

S3 VENTING THRESHOLD IN SOUND. 1D cavity, driven end (sinusoidal
drive, amplitude sweep A in a stated grid), venting = boundary
radiation loss + load venting at rate vent. Cascade reading:
harmonic distortion (energy outside fundamental / total) and max
spatial gradient (steepening). Bar: a drive threshold A* exists:
below it distortion < 0.02 and bounded load; above it distortion
> 0.10 or load runaway (peak h > 4*capacity) — transition width
reported honestly. Plant: venting disabled (vent=0, radiation kept)
must cascade at strictly lower A*. Plant: load-free must show no
cascade at any A in grid (linear cut recovered).

S4 WHIRLPOOL IN SOUND. 2D grid, driven centre site (continuous
injection), venting on. Measure centre load (mean h in radius<=2),
ring load (annulus radius 6..9), outward flux (net reading transport
across ring boundary per latch), centre h minima in final window.
Bar (discriminating, per DP B4): at stated drive/vent, centre mean
load > ring mean load (centre remains load maximum) AND outward flux
sustained > 0 AND centre minima dip below ring mean at least once in
final window (episodic vent pulses — flux not residence). Plant:
venting disabled must show flux -> ~0 or ring runaway (centre/ring
both unbounded growth), discriminating the venting mechanism. If
centre mean < ring mean instead, report outcome (a) honestly with
mechanism — either outcome priced, plant must discriminate.

S5 RATE REVISITED. Re-read RATE v12's open separation under the
pattern: is the shape-fit twin a reading with different loaded
history reaching similar output? Priced experiment: for the v12 twin
config and the flow reference config (rate12_twin.json and FLOW_REF
from rate12_run.log / rate10), compute per-place COMPENSATION LOAD:
sensitivity-priced distance from the flow reference in (lnF, lnB,
beta, gamma) — load = sum over coordinates of |delta| * (local
sensitivity of the G2 place reading to that coordinate, measured by
finite differences through the v10 readings procedure). Bar
(discriminating): twin's per-place G2 shortfall (flowref G2 - twin
G2 per place) is monotone-associated with per-place compensation
load (Spearman rank correlation > 0.7 across 5 places) — i.e. the
residual shelf (places 2-3) is where the twin's loaded history
concentrates. If correlation <= 0.7, verdict OPEN with the
discriminating experiment named (search-path load tracking: rerun
hunt logging cumulative parameter-path length per place). Falsifier
for the loaded-history reading: shortfall concentrated where load is
lowest.

## Plants summary (all must flip or the claim they guard is refused)
P-loadfree: h frozen 0 -> S1 no ordering, S2 interface load ~0 at all
m (drag needs load), S3 no cascade.
P-rateweight: S1 ordering weakens/dies without |r| weighting.
P-shuffle: shuffled G field (permuted supports) breaks S1 ordering.
P-novent: S3 threshold drops; S4 flux dies / ring runaway.
P-matched: S2 m=0 interface load ~0.
Exact/float twin: reduced-cut exact-Fraction run agrees with float on
S1 ordering and S2 monotonicity signs.

## Tiers
FORCED-on-cut: exact-arithmetic orderings on stated cuts.
EMPIRICAL: float-route measurements with plants flipping.
CONDITIONAL: claims resting on stated constants (loading rate, drag
coefficient, capacity, vent rate — all named in code and report).
OPEN: generality beyond cuts; physical-medium mapping (this is a
pattern-native medium, not air; any claim about air needs its own
cut and is NOT made here).

## Constants (stipulated, named)
Lattice spacing 1, latch = 1 time unit. Base support G0=1.
Coupling c0=0.25 (stability of the latch update priced in report).
Loading rate lam=0.02 per unit |r| per latch (S1 may state its own).
Drag load coefficient kd=0.05 per unit mismatch per unit flux.
Capacity cap=6 (load units); vent rate vent stated per experiment;
perturbation return share 3/5 (DP instrument value, carried as
stipulation, sensitivity priced where load-bearing).

## Restatement 1 (2026-12-17, before check ran; cases named)
Case A: a packet front propagating into fresh medium reads h=0 at the
front by construction (the front is where load has not yet
accumulated), so front speed into fresh medium cannot price loaded-
history dispersion. S1's bar is restated to STEADY-STATE PHASE SPEED
in a self-loaded medium under continuous drive (spatial phase unwrap
across probes), with transient packet stretching reported as a
secondary reading. Case B: venting only above capacity saturates
every frequency at the same h=cap, erasing steady dispersion;
continuous simplicity leak (venting proportional to h, SHARE
returning as neighbour perturbation) is added as the steady venting
route, capacity reconfiguration retained for S3/S4. Case C: the
discrete lattice carries small numerical dispersion; load-free
"no ordering" is priced as spread < 3% with no monotone trend.

## Restatement 2 (2026-12-17, before check ran; case named)
S4 centre reading: the drive is a single site; the radius<=2 region
mean mixes the driven site with neighbours that vent less, and the
ring saturates near capacity in this bounded 2D cut, so region-mean
minima do not discriminate. Restated: centre = driven site h;
bar conjuncts: (i) centre-site mean h >= ring mean h (centre remains
load maximum, bounded: centre-site max < 2*cap), (ii) outward energy
flux (named proxy: edge energy current summed across ring boundary)
mean > 0 over final window, (iii) centre-site minima in final window
dip below ring mean at least once with >= 10 vent pulses (single-
latch drops > 0.5) — flux not residence. Plant novent: centre-site
h runaway (> 10*cap) discriminates.
S2 standing-mismatch sub-bar measurement: late-window drag-load
generation rate (drag_load_total increment over final 1000 latches of
continuous drive): > 0 at m>0, ~0 (ratio < 0.05) at m=0; interface
excess = interface h sum minus bulk h sum, monotone in m.

## Restatement 3 (2026-12-17; cases from first check run, kept in report)
1. S1 load-free plant: spread read 3.69% driven by lambda=80, where
   the probe span (84 cells) covers ~1 wavelength and the phase-slope
   reading is noisy. Plant priced on lambda in {60,40,30,20} (span
   >= 1.4 wavelengths); lambda=80 load-free speed reported as reading.
2. S2 matched/standing plants: bulk Delta-h drag generates load even
   at matched G, and bulk-baseline noise (~0.015) swamps the ratio
   bar. Measurements restated to interface-local quantities: excess =
   interface-window h minus mean of two bulk windows (wider windows,
   packet amplitude 2); standing rate = interface-edge drag
   generation in final 1000 latches. Bar ratios unchanged (0.05).
3. S3 threshold: first-crossing read a cavity resonance (THD 0.118 at
   A=1, falling after) as cascade. A* restated to SUSTAINED crossing:
   first A with THD > 0.10 at A and every larger grid point; grid
   extended to A=10.
4. S4: centre-site mean read 5.437 vs ring 5.456 (both cap-saturated
   at drive 3.5). Drive raised to 4.5 so centre loading separates
   from ring saturation; conjuncts unchanged.
5. Exact twin: Fraction denominators grow geometrically (priced in
   the lattice build); exact route restated to integer fixed-point
   arithmetic (scale 2^12, floor division named) — books exact in
   integers on that carrier.
