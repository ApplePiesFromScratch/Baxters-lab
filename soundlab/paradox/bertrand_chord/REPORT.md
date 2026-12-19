# Bertrand chord instrument — report (Paradox Treasures Ep 4, 2026-12-19)

Seal: SEAL.md, committed d4c975c before any run. Publishing status
this run: available true. Prior paradoxes checked (manifest +
podcast dir): Ep1 missing fundamental, Ep2 whisper vowel, Ep3
Simpson reversal. No repeat.

## Verdicts (check_bertrand.py re-reads shipped samples.csv)

Check run from the instrument directory and from /tmp: exit 0
both. Rows read: 600000 (200000 per procedure), asserted > 0.

- B1 analytic PASS: exact readings P1 1/3, P2 1/2, P3 1/4,
  pairwise distinct.
- B2 Monte Carlo PASS (conjunctive): estimates P1 0.33467
  (66934/200000, abs error 0.001337), P2 0.499425 (99885/200000,
  error 0.000575), P3 0.249775 (49955/200000, error 0.000225).
  Margins against the sealed 0.005 bar: 0.003663, 0.004425,
  0.004775; minimum margin 0.003663 reported, no averaging.
- B3 plants all flip:
  (a) procedure swap (P3 carrier, P2 geometry/event): estimate
      0.24965 — reading moved 1/2 -> 1/4 with geometry untouched.
  (b) boundary: d = R/2 - 0.001 longer; d = R/2 equal, not
      longer; d = R/2 + 0.001 not longer.
  (c) invariance R = 2 + rotation: P1 estimate 0.33467, within
      bar of 1/3. Scale/rotation are labels on this cut.
  (d) wrong carrier (uniform d labelled P3): estimate 0.499645,
      P3 bar refuses. The check reads the carrier, not the label.
  (e) dropped procedure column: parser refuses ("missing field
      procedure: parser read zero records for it").
- B4 two routes PASS: build (in-memory floats) vs check
  (recomputed from shipped CSV) diffs 0.0 per procedure;
  field-order-shuffled copy gives identical counts.

## Mechanism (density over the distance axis)

Empirical densities per 0.1-wide d bin (from shipped samples.csv)
against analytic densities at bin centres:

- P1 (angle carrier): empirical 0.648, 0.649, 0.659, 0.686,
  0.705, 0.756, 0.837, 0.967, 1.227, 2.865; analytic
  (2/pi)/sqrt(R^2-d^2) at centres 0.637 ... 2.039. The last bin's
  empirical average exceeds its centre value because the density
  diverges at the rim (integrable singularity): the endpoints
  carrier piles short chords near the rim, where endpoints land
  close together. CDF check: (2/pi)*asin(1/2) = 1/3 exactly.
- P2 (distance carrier): empirical 0.988-1.005 across bins;
  analytic constant 1/R. Even spread over distance.
- P3 (area carrier): empirical 0.099, 0.297, 0.502, 0.701,
  0.899, 1.107, 1.294, 1.513, 1.704, 1.885; analytic 2d/R^2 at
  centres 0.1 ... 1.9. Area carrier piles chords outward: rings
  far from the centre hold more area, so more midpoints land
  there, and those chords are short.

The event reads only d < R/2. The three readings differ because
the three carriers charge different density to the same d axis
below and above R/2. The carrier does the deciding; "random"
never priced it.

## Claims, tiered

- C1 FORCED-on-cut (analytic, given each procedure's definition)
  with EMPIRICAL Monte Carlo agreement: P1 1/3, P2 1/2, P3 1/4.
- C2 FORCED-on-cut: "the probability that a random chord is
  longer" without a named procedure is no-reading. Three honest
  procedures inside the plain words produce three readings;
  naming the procedure dissolves the contradiction into three
  different questions.
- C3 OPEN: which procedure a physical random chord (Jaynes's
  tossed straws) matches. Jaynes priced added invariance demands
  (the answer should not change if the circle is moved or
  resized relative to the tossing) and read P2 on that priced
  cut; the invariance demand is an added theta, not a property
  of the noun. Deciding routes: a physical tossing measurement,
  or an explicit pricing of which invariances the questioner
  demands. This instrument's own pseudorandom generator is also
  a named procedure (seeds sealed), not a window on pure chance.

## What the misses taught (mechanisms, not errata)

No sealed bar missed on the first run. Two readings still taught
mechanisms: the P1 rim bin (a centre-point comparison understates
a bin whose density diverges inside it — compare integrals, not
centres, when the carrier piles up at a boundary), and the
wrong-carrier plant (a label reading 0.499645 under a P3 name is
refused only because the check recomputes from d; a check trusting
the shipped "longer" flag would have passed a mislabelled file —
provenance is part of the reading).

Files: SEAL.md, build_bertrand.py, check_bertrand.py,
samples.csv (11400020 bytes, 600000 rows), build_output.json,
check_output.json.
