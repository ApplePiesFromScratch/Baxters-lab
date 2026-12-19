# SEAL — Simpson-reversal instrument (Paradox Treasures Ep 3)

Sealed 2026-12-18 before any run. Bars below are fixed; a failed bar
restates the claim with its case, never edits the bar.

## The system and its own alphabet (honest generation)

System: a two-treatment, two-stratum success table. Its own alphabet,
nothing imported:

- Treatments T = {A, B}. Strata S = {mild, severe} (kinds of case).
- Carriers: each cell (t, s) carries attempts n(t,s) and successes
  k(t,s), integers, 0 <= k <= n.
- Load rules (what each carrier charges): the cell rate k/n charges
  performance inside one kind of case. The pooled rate for a treatment
  charges performance AND case mix: pooled(t) = sum_s k(t,s) /
  sum_s n(t,s), which equals the share-weighted average of cell rates
  with weights n(t,s)/sum_s n(t,s). The noun "the better treatment"
  prices only the cell rates; the shares (who carried which load)
  were never priced.
- Admitted constructions: any table in this alphabet. The sealed
  table: A mild 80/100, B mild 9/10, A severe 2/10, B severe 30/100.

Engineered break: the sealed table is admitted by the alphabet, and
two honest routes inside the rules disagree: the stratified route
(compare cell rates inside each stratum) ranks B above A in both
strata, while the pooled route (add successes, divide by attempts)
ranks A above B. Production enacts the noun's negation: "B is better"
and "A is better" are both produced by the system's own operations.
If the bars below fail, the break was not engineered on this cut and
the episode says so plainly.

## Frame

- V: the sealed table above; rates as exact Fractions in the check
  route, floats in the build route (two routes, agreement required).
- G: (route 1) stratified comparison of cell rates; (route 2) pooled
  comparison; (mechanism route) share-weighted identity and the
  equal-weight standardized rate.
- theta (admission bars):
  - B1 reversal (conjunctive): B_mild > A_mild AND B_severe >
    A_severe AND A_pooled > B_pooled, all strict, decided on the
    shipped table.csv re-read from disk.
  - B2 mechanism: (i) pooled(t) equals sum_s share(t,s)*rate(t,s)
    exactly (Fraction equality) for both treatments; (ii) the
    equal-weight standardized rate (weights 1/2, 1/2) ranks B above
    A. Falsifier: standardized rate still ranks A above B.
  - B3 plants flip: (a) equalize load — every cell 100 attempts at
    the sealed cell rates (A mild 80, B mild 90, A severe 20,
    B severe 30 successes) — pooled ranking must flip to B above A;
    (b) swap treatment labels A<->B — every B1 inequality must flip
    sign; (c) load sweep — hold cell rates and A's shares fixed,
    vary B's severe share s over hundredths in [0,1]: pooled B(s)
    must decrease in s (slope sign derived: severe rate minus mild
    rate), cross pooled A exactly once inside (0,1), with pooled B
    above pooled A at s = 0.10 and below at s = 0.90 — load alone
    flips the winner with cell rates untouched; (d) invariance —
    rename the strata (swap the names mild/severe, numbers stay
    attached to their rows): every reading must be unchanged. A
    label is not a load.
  - B4 coverage: the check re-reads the shipped table.csv (4 data
    rows asserted, executed-count sentinel printed) and re-decides
    B1-B3 with Fraction arithmetic independent of the build route's
    floats; the two routes must agree on every inequality.

## Claims and tiers (pre-registered)

- C1 "the sealed table reverses: B wins both strata, A wins pooled":
  FORCED-on-cut if B1 + B4 pass (exact arithmetic, two routes).
  Falsifier: any B1 inequality failing on the re-read table.
- C2 "the reversal is carried by unequal load shares, and equal
  shares cannot reverse in this system": FORCED-on-cut if B2 + B3
  pass; the general clause is a scoped theorem of the alphabet —
  with common positive weights w, 1-w, the pooled difference is
  w*diff_mild + (1-w)*diff_severe, so same-sign stratum differences
  cannot pool to the opposite sign. Falsifier: B2(ii) or any B3
  plant failing to flip as sealed.
- C3 "the table alone prices which treatment a new case should
  get": OPEN. The table carries no assignment carrier (how cases
  came to be in each cell). The deciding route is the assignment
  procedure: if stratum is a pre-treatment kind of case and
  assignment inside each stratum is comparable, the stratified cut
  prices the treatment effect; the table itself cannot refuse
  either reading. Falsifier for OPEN: an assignment-free argument
  that one cut prices the decision from the table alone.

## Dissolution under test (stated, not assumed)

"The better treatment" and "the overall success rate" as nouns
freeze one procedure's reading (the pooled route) into a property
of the treatment. The pooled reading charges performance times
case mix; the stratified reading charges performance inside each
kind of case. If C1 and C2 pass, the paradox dissolves into
bookkeeping: name the weights each reading charges. What stays
OPEN (C3) is which bookkeeping prices a decision — that needs the
assignment procedure, a carrier the table does not contain.
