# SEAL — Bertrand chord instrument (Paradox Treasures Ep 4)

Sealed 2026-12-19 before any run. Bars below are fixed; a failed bar
restates the claim with its case, never edits the bar.

## The system and its own alphabet (honest generation)

System: chords of a circle, radius R = 1 (scale plant below prices R).
Its own alphabet, nothing imported:

- Carriers: a chord, read by its distance d from the centre,
  0 <= d <= R. Chord length L(d) = 2*sqrt(R^2 - d^2).
  Sign derivation (one line): dL/dd = -2d/sqrt(R^2-d^2) <= 0, so
  length falls as distance grows; the sign is derived, not nudged.
- The event, in the system's own terms: an inscribed equilateral
  triangle has side sqrt(3)*R. L(d) > sqrt(3)*R iff
  4(R^2-d^2) > 3R^2 iff d^2 < R^2/4 iff d < R/2 (d >= 0).
  At d = R/2 the chord equals the side; "longer" refuses equality.
  The threshold is named on the distance cut; the length cut is
  equivalent by the derived monotonic map, not by assertion.
- Load rules (what "random" charges): a picking procedure is a
  probability measure over chords. Three procedures, each honestly
  described by the same plain words "pick a random chord":
  - P1 endpoints: two independent points uniform on the
    circumference (uniform over angle, the angle carrier).
  - P2 radial: a direction uniform over angle and a distance d
    uniform over [0, R] (uniform over distance, the d carrier);
    the chord is perpendicular to that direction at distance d.
  - P3 midpoint: the chord's midpoint uniform over the disk's area
    (uniform over area, the area carrier); d = R*sqrt(u),
    u uniform over [0, 1].
  The noun "the probability that a random chord is longer" prices
  none of these carriers. "Uniform" is uniform over a named
  carrier or it is an unpriced absolute.

Engineered break: all three procedures are admitted by the plain
words, the event and geometry are held fixed, and the system's own
operations produce three different readings for one noun. The
production enacts the noun's negation: "the probability" is three
numbers, so it was never a property of the chord set alone. If the
bars below fail, the break was not engineered on this cut and the
episode says so plainly.

Analytic readings (derived here, before any run):
- P1: fix one endpoint by rotation; the second is uniform over
  angle. The chord is longer iff the second point lands in the arc
  between the other two triangle vertices, one third of the circle.
  Reading: 1/3.
- P2: longer iff d < R/2 with d uniform over [0, R]. Reading: 1/2.
- P3: longer iff the midpoint lies in the disk of radius R/2;
  area ratio (R/2)^2 / R^2 = 1/4. Reading: 1/4.

## Frame

- V: R = 1; event d < R/2; procedures P1, P2, P3 as above;
  Monte Carlo N = 200000 chords per procedure, seeds 20261219
  (P1), 20261220 (P2), 20261221 (P3), sealed here.
- G: (route 1) closed-form analytic derivation per procedure;
  (route 2) Monte Carlo counting on shipped samples.csv re-read
  from disk by the check; (mechanism route) density over d per
  procedure: P2 density constant 1/R; P3 density 2d/R^2 (area
  carrier charges more at larger d); P1 density derived from the
  angle carrier in the report. The mechanism claim: the readings
  differ because the densities over the same d axis differ.
- theta (admission bars):
  - B1 analytic (conjunctive): the three exact readings are
    1/3, 1/2, 1/4 as Fractions, pairwise distinct.
  - B2 Monte Carlo (conjunctive, minimum margin reported, no
    averaging across procedures): for each procedure,
    |estimate - exact| < 0.005, estimate recomputed by the check
    from the shipped samples.csv (row count asserted = 3N > 0).
    Standard error at N = 200000 is about 0.0011, so the bar is
    about four and a half standard errors.
  - B3 plants flip:
    (a) procedure swap: hold geometry and event fixed, swap the
        P2 carrier (d uniform) for the P3 carrier (d = R*sqrt(u))
        under the P2 label in a plant run: the reading must move
        from within 0.005 of 1/2 to within 0.005 of 1/4. The
        carrier, not the geometry, carries the reading.
    (b) boundary probes: d = R/2 - 0.001 reads longer;
        d = R/2 + 0.001 reads not longer; d = R/2 exactly reads
        equal, not longer. Probes sit on both sides of the
        boundary and on it; the status must flip across it.
    (c) invariance: R = 2 with the same procedures (threshold
        R/2 scales with R) and a fixed rotation of all angles:
        analytic readings unchanged exactly; Monte Carlo readings
        within 0.005 of the same exact values. Scale and rotation
        are labels on this cut, not loads.
    (d) wrong-carrier refusal: feed the check samples generated
        with d uniform over [0, R] but labelled P3: the check's
        P3 bar must refuse (reading near 1/2, not within 0.005
        of 1/4). A check that cannot refuse a mislabelled carrier
        is decorative.
    (e) dropped-field refusal: a samples file with the procedure
        column dropped must be refused by the check parser
        (record count for the missing field is zero; fail-closed
        is not ran).
  - B4 two routes agree: build route (floats, in-memory) and
    check route (re-reads shipped samples.csv, counts by header
    name, field order shuffled in a plant copy must give the same
    counts) agree per procedure within 0.001.

## Claims and tiers (priced before the run)

- C1: given each procedure's definition, its reading is
  1/3, 1/2, 1/4 respectively. Tier if B1+B2 pass:
  FORCED-on-cut (analytic) with EMPIRICAL Monte Carlo agreement.
  Falsifier: any procedure's Monte Carlo reading lands outside
  0.005 of its analytic value, or the analytic derivation's
  boundary plant (b) does not flip.
- C2: the three readings differ because the procedures charge
  different densities over the same distance axis; "the
  probability" without a named procedure is no-reading, not a
  disputed reading. Tier if B3(a),(d) pass: FORCED-on-cut.
  Falsifier: the procedure-swap plant fails to move the reading,
  i.e. geometry alone decides.
- C3 OPEN: which procedure a physical "random chord" (straws
  tossed at a drawn circle, in Jaynes's version) corresponds to.
  The deciding reading is a physical tossing procedure plus the
  invariance demands priced on it; no bar in this seal decides
  it, and the episode keeps it OPEN.

## Insight check carried into this seal (2026-12-19)

Journal check this run: 99 entries PASS, 0 OPEN; OUTPUT-AS-WORLD
32, CUT-SLIP 17, SIGN-SLIP 7, AUDIT-TRUST 6, FRAME-INHERIT 6,
CLOSURE-PULL 5, SEARCH-ORDER 4, CARRIER-CHECK 2. Applied:
every number in the episode is introduced by its producing
procedure (OUTPUT-AS-WORLD); cuts named before tiers, threshold
named on the distance cut with margin R/2 - d (CUT-SLIP, Lesson
10's margin form); the dL/dd sign derived in one line and probed
at the boundary (SIGN-SLIP); the check re-reads the shipped CSV
with a positive record count and a dropped-field refusal
(AUDIT-TRUST); "uniform" is never billed as absolute — uniform
over angle, distance, or area, three inherited frames priced
separately (FRAME-INHERIT); the carrier (density over d) is
priced as what does the work, per the AV-LAB carrier lesson
(CARRIER-CHECK); no reading is called "the probability" without
its procedure (CLOSURE-PULL: a noun with three readings is
no-reading until the procedure is named).
