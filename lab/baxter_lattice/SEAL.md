# SEAL — Baxter lattice (RESTATED 2026-12-17, with case)

## Restatement case
The first seal (commit 71857b4) defined stability by spectral radius —
a linear-algebra criterion imported from classical lattice theory.
James's correction (2026-12-17): "Dont import rules. Our model only
be careful." Spectral radius is therefore REFUSED as a design rule.
It survives only as a labelled comparison reading in the exploration
log, never as the selection criterion. This restatement is the rigor
working: the case is named, the bars move, nothing is hidden.

## Imported-rule refusal (standing for this build)
Any criterion not derivable from PL/RATE mechanics is refused as a
design rule. Classical results (SC/BCC/FCC densities, Kepler, Thue)
may appear only as labelled comparison readings for orientation,
tiered as such — never as the bar the design must clear. Geometry
primitives are PL-native where possible: headings as (P:Q) pairs in
the Eisenstein basis; exact Eisenstein arithmetic is arithmetic, not
a rule import, and is allowed.

## The idea (PL-native)
Sites are carriers holding Readings (v, r) — value and rate channels
(framework kernel pl/PROCESS.py: Reading, Leibniz mix
(a,b)*(c,d) = (ac, ad+bc), rate(P,G) = P.r/G.r, Theta refusal).
A lattice for Baxter is a geometry for PROPAGATION: rate readings
move neighbour to neighbour under the framework's own load mechanics
(kernel mechanism: demand = own load + coupled loads (drag);
speed = support/(support+demand); reconfigure when demand > theta;
venting conserves load to the ledger; history accrues with
propagation). The lattice is FOR: rate propagation that stays inside
its theta budget — no rate blow-up, no refusal cascade — per carrier.

## V / G / theta (from PL)
- V: Q (exact Fractions) for readings, squared distances, density and
  kissing counts. Float64 only as a twin for the dynamics simulation,
  anchored by an exact-Fraction twin on a smaller cut.
- G: the PL maps only — Reading addition, Leibniz mix, division by
  integer carrier counts (weighing), rate(P,G); the mechanism load
  rules transcribed below; Eisenstein (P:Q) heading arithmetic for
  stacking offsets; neighbour channels declared as part of G.
- theta: the rate budget THETA (declared below). A site whose reading
  would exceed budget reconfigures: it vents load to the ledger
  (conserved, counted) — a refusal event. Both-refuse is no-reading.
  Any claim needing a non-PL criterion is refused as a design rule.

## The lattice family (exact, PL-native headings)
In-plane Eisenstein basis (touching distance 1):
  a1 = (1, 0, 0),  a2 = (1/2, sqrt(3)/2, 0).
Layers at z = n*h. Stacking offset heading in (a1:a2) coordinates:
  offset = (1/2 - u) * a1 + (2u) * a2,   u rational in [0, 1/6],
i.e. Cartesian offset (1/2, sqrt(3)*u). u = 1/6: centroid registry
(heading (1:1) scaled); u = 0: edge-midpoint registry (heading (1:0)).
Stackings: ABAB (offset alternates) and ABC (offset accumulates).
h^2 rational; admissible h^2 >= h_touch^2(u) = 3/4 - 3u^2 (no overlap;
verified by exact shell enumeration — overlap is a geometric reading,
refused parameters, not a moved bar).
Every squared inter-site distance is rational (dx rational,
dy^2 = 3*(rational)^2, dz^2 = integer^2 * h^2).
Geometric readings (reported, never selection criteria):
  density = pi / (3*sqrt(3*h^2))  [sphere diameter 1]
  kissing number = exact count of sites at d^2 = 1.

## Neighbour channels (declared G)
Propagation channels connect sites with d^2 <= 2 (channel reach
sqrt(2) x touching distance). Sensitivity cuts d^2 <= 1 and d^2 <= 3
are run and reported; the selection must not depend on hiding them.

## RATE-native propagation (the stability definition)
State: each carrier holds Reading(v_i, r_i); support field v_i = 1
(uniform support cut, declared). Load L_i = r_i (rate carried; seeds
are nonnegative). One latch, mechanism rules transcribed:
  demand_i = r_i + (1/k_i) * sum_{j~i} r_j     [own load + drag]
  speed_i  = 1 / (1 + demand_i)                [support/(support+demand)]
  outflow_i = speed_i * r_i                    [load that moves]
  r_i' = r_i - outflow_i + sum_{j~i} outflow_j * (1+eta) / k_j
         [moved load accrues history factor (1+eta) in transit]
  theta reconfigure: if r_i' > THETA, vent_i = r_i' - THETA,
         r_i' := THETA, ledger += vent_i, refusal event counted.
Load vocabulary (framework overflow modes): fixed point exists /
load grows geometrically / gradient on its own level / no seed
(rate(P,G) with G.r = 0 refuses Theta — no seed, no propagation).
Verdicts per run:
  CLEAN   settles (max |r'-r| < 1e-9, no vents that latch, AND
          final spread max(r)-min(r) < 1e-6: one global reading)
          with zero vents over the whole run;
  VENTED  settles after >0 vents (budget spent, then stable);
  UNSETTLED  no settle within N latches.
Growth cut (eta > 0): verdict BOUNDED if peak load and vent rate
over the final 100 latches are stationary (no geometric growth);
CASCADE otherwise.
Settle-definition amendment case (2026-12-17, first verification
run): the severed-channel plant exposed per-component fixed points
masquerading as settled — disconnected layers each sit uniform,
max |dr| = 0, vents = 256, and the plant's composite BEAT the
chosen lattice while the slab discontinuity survived forever.
Propagation that never crosses layers has not propagated: settle
now requires global spread < 1e-6 (one reading), not merely a
stationary state. The plant caught the definition; the definition
is restated, the plant stands.

## Test bench (declared before runs)
Torus supercells, equal carrier count N = 512 for every lattice
(SC 8^3; BCC/FCC 8^3 primitive translations; family 8x8x8 layers).
Seeds: SLAB — r = 6 on carriers with layer-fraction < 1/2, else 0;
SPIKE — r = 4 on the central carrier, else 0. THETA = 5, eta = 0
(primary cut), N = 5000 latches, settle eps = 1e-9. Growth cut:
eta = 1/16, SPIKE seed, 600 latches. Bench-length amendment case
(2026-12-17, first bench run): at N = 600 every graph — classical
and family alike — read UNSETTLED on the slab seed, because
speed = 1/(1+demand) throttles outflow under load and slab
homogenization takes longer than 600 latches on every graph. The
bench cut did not cover the settling phenomenon it claims to price
(coverage floor). N = 5000 covers it; seeds, budget, composite and
bars are unchanged, and the 600-latch readings are kept in the
exploration log as the case.
Composite RATE score (lexicographic, minimize):
  (unsettled seeds, slab vents, slab peak demand,
   slab settle latches, spike settle latches, spike peak demand)
with unsettled settle latches counted as 5000 + 5000 penalty.
Composite amendment case (2026-12-17, verification run): vents-first
ordering rewarded non-propagation — the severed-channel plant
vented only 256 times precisely because its load never crossed
layers, and ranked "better" than the chosen lattice while never
settling. A propagation that does not propagate is not stable;
unsettled seeds now rank first. All grid and classical points on
the primary cut settle, so the selection pool ordering is
unchanged; the plant comparison is what the amendment repairs.

## Selection rule (sealed)
Grid: u = k/24, k = 0..3 (centroid registry k=4 excluded — the
Baxter lattice must be a distinct stacking, not HCP renamed);
h^2 = h_touch^2(u) + m/60, m = 0..30; stackings ABAB, ABC.
Chosen = grid point minimizing the composite RATE score.
Tie-break: smaller (u, h^2) denominators, then ABAB.
Classical neighbour graphs (SC/BCC/FCC/HCP) run the identical bench
as comparison readings. The chosen lattice must beat at least one
classical graph ON THE RATE CRITERION (strictly smaller composite),
or the report prices the failure honestly with the bench table.

## Sealed bars
- B1 (reading): chosen density closed form; independent route
  (scrambled-Sobol quasi-Monte Carlo in the fundamental cell,
  explicit candidate-site search, 8 replicates) agrees within 1e-4;
  voxel cell-count (two grids + Richardson) reported alongside.
- B2 (reading): kissing number exact (Fraction d^2 == 1 count over a
  box proven to cover the shell); float brute-force agrees.
- B3 (RATE stability): chosen lattice reaches a fixed point (CLEAN
  or VENTED) within 5000 latches on both seeds at THETA = 5, eta = 0;
  growth cut (eta = 1/16) verdict BOUNDED; beats >= 1 classical
  graph on the composite RATE score at equal carrier count, or the
  report prices why not. Exact-Fraction twin (N = 64 cut, 10
  latches) agrees with float dynamics to 1e-9. Twin-length amendment
  case (2026-12-17): exact Q dynamics triples denominator bit-length
  per latch (measured: 7, 30, 97, 300, 910, 2740, 8231, 24702 bits
  over latches 1-8 — geometric load growth in the exact carrier,
  the framework's own overflow vocabulary observed in the
  instrument); 20 latches is computationally unreachable, 10
  latches anchors the float twin and the bit growth itself is
  reported as a reading.
  Sensitivity: channel
  cuts d^2 <= 1 and d^2 <= 3 recomputed for chosen + classicals.
- B4 plants: (a) SC density path reads pi/6 to 10 digits (reading
  plant); (b) offset plant: atop stacking AA (offset heading (0:0))
  stretched to h^2 = 9/4, where interlayer channels (d^2 = 9/4 > 2)
  are severed and rate propagation cannot cross layers — must read
  a strictly worse composite RATE score than the chosen lattice
  (UNSETTLED slab). Amendment case (2026-12-17, before any bench
  run): the original AA plant at h^2 = 1 has 20 channels and strong
  cross-layer coupling by hand count, so it cannot serve as a
  worse-load control; the severed-channel version controls the
  mechanism the plant exists to test. (c) theta-budget plant: THETA
  tightened 5 -> 2 on the SPIKE seed must flip the chosen lattice's
  verdict (CLEAN -> VENTED: vents appear where there were none).

## Tiers
- Density/kissing readings: FORCED-on-cut (exact arithmetic).
- RATE verdicts: FORCED-on-cut within the declared bench (the bench
  is the cut; dynamics float twin anchored by exact Fractions).
- "Beats a classical graph": CONDITIONAL on the declared bench
  (seeds, budget, channel cut) — bench parameters are stipulated
  G/theta, named, with sensitivity cuts reported.
- Classical densities/optimality: labelled comparison readings only.

## Falsifiers
- B1 fails if |QMC - closed form| > 1e-4. B2 fails if counts differ.
- B3 fails if chosen is UNSETTLED on either seed, growth verdict is
  CASCADE, Fraction twin disagrees > 1e-9, or no classical graph is
  beaten (then the headline is REFUSED and priced, not softened).
- Any plant not flipping kills the corresponding claim's tier.
