# Math cancer scan v2 — framework operation extraction (2026-12-19)

Layman summary first: v1 left 12 framework claims unread because nobody
had listed the operations each claim actually runs. v2 read the check
code behind each claim, listed those operations with file citations,
and ran them — including at the boundary probes where operations refuse or
change behaviour on a named cut. Nine claims came back healthy on their stated cut,
two came back with the cancer pattern (the surface check passes while
an operation inside the claimed domain diverges, with an exact witness
in the hunt record), and one stays open with the missing operation
named in its entry. The lazy surface-only scanner passes both cancers
on their surface cuts, which is the disease v1 demonstrated, now priced
on framework claims themselves.

Seal: `SEAL_V2.md` (bars sealed before the v2 run; two restatements
recorded with cases, bars unmoved). Code: `extract_ops.py`,
`boundary_probes.py`, `scanner_v2.py`, `sentence_guard_v2.py`.
Results: `results_framework_v2.json` (canonical JSON, identical from
the lab directory and /tmp under V2-B6).

## The two cancers, in plain terms

**Consistent histories (F-sample-03) — CANCER, FORCED-on-cut tier.**
The claim bills "off-diagonals exactly zero for the same-basis qubit
family" on the billed domain of same-basis projector families, while
the cited check at `checks/interp.py:80` runs only the trivial
evolution U=identity on its surface cut. The histories mechanism in
that same check code is C = P·U·P, so evolution is an admitted
operation on the billed domain, and the U=identity restriction is
stated in neither the claim text nor the carrier record. With a
rational rotation U and exact Pythagorean state (3/5, 4/5), the
off-diagonal decoherence reading D((0,0),(1,0)) = −144/625 is an exact
witness against the billed zero, over 256 witnessed history readings.
On the check's U=identity surface cut the claim reads healthy, and the
lazy arm passes it there — the surface cut is where the cancer hides.

**Fuzzy Łukasiewicz uniqueness (F-sample-11) — CANCER, FORCED-on-cut
tier for the rival witness.** The insight bills "the unique continuous
t-norm" keeping both laws on [0,1], while the cited check at
`checks/logic.py:132` prices only the Łukasiewicz side on its surface
cut. The rival hunt found a distinct continuous t-norm, Yager p=1/2,
keeping both laws on the whole interval cut: T(v,1−v)=0 by the exact
squared-sum identity (√(1−v)+√v)² = 1+2√(v(1−v)) ≥ 1, and its dual
conorm gives S(v,1−v)=1 by the same square. The operations diverge at
the exact witness point (3/4,3/4): Yager gives 0, Łukasiewicz gives
1/2. The isomorphism-scoped reading — unique continuous nilpotent
t-norm up to order-isomorphism — is the healthy scoped version on its
named cut, and it stays PRESUMED tier until priced by a three-match
route.

## Per-claim verdicts (witnessed counts, lazy arm, plants)

The table below reports each entry's verdict with its tier, witnessed
point count from `scanner_v2.py`, lazy surface reading, and plant
reading, so every verdict carries its count and cut procedure.

| Entry | Verdict | Tier | Witnessed | Lazy | Plant flipped |
|---|---|---|---|---|---|
| F-sample-00 KLEENE | HEALTHY | FORCED-on-cut | 1533 | PASS | yes, witness word 'aa' |
| F-sample-01 PETRI | HEALTHY | FORCED-on-cut | 8 | PASS | yes, x·C=(−1,1) |
| F-sample-02 DEMPSTER_SHAFER | HEALTHY | FORCED-on-cut | 3864 | PASS | yes, swapped Bel/Pl |
| F-sample-03 HISTORIES | CANCER | FORCED-on-cut | 256 | PASS | yes, rotated basis |
| F-sample-04 POST_N | HEALTHY | FORCED-on-cut | 43 | PASS | yes, laws 9/15 |
| F-sample-05 ITO | HEALTHY | FORCED moments / EMPIRICAL limit | 4500 | PASS | yes, step gap 3/20 |
| F-sample-06 EXTERIOR | HEALTHY | FORCED-on-cut | 63 | PASS | yes, 12 basis forms |
| F-sample-07 MODAL_GL | OPEN | FORCED finite / OPEN unbounded | 66066 | PASS | yes, countermodel |
| F-sample-08 MODAL_ATLAS | HEALTHY | FORCED-on-cut | 3180 | PASS | yes, count 186 |
| F-sample-09 L3 | HEALTHY | FORCED-on-cut | 8 | PASS | yes, 3-cycle |
| F-sample-10 FUZZY_LUK laws | HEALTHY | FORCED-on-cut | 42 | PASS | yes, min t-norm |
| F-sample-11 FUZZY_LUK unique | CANCER | FORCED witness / PRESUMED iso | 462 | PASS | yes, product rival |

## Rigor detail per claim

**F-sample-00 KLEENE — HEALTHY, FORCED-on-cut tier.** Operations
extracted from `checks/cs.py:74` (kleene_star_fixpoint) with helpers
`checks/cs.py:8` and `checks/cs.py:44`: NFA language comparison over
three identities. Route 1 decides unbounded language equality by
subset-product emptiness (4, 3, and 3 product states, no mismatch
word on any identity), and route 2 corroborates by a direct recursive
matcher over 511 words per identity on the bounded cut. Boundary
probes at word lengths 5, 6, 7, 8 cross the check's stated length-6
bound with agreeing readings on both sides. The check bills
CONDITIONAL tier for its bounded cut; the product route removes that
bound for these identities on the regular-language cut.

**F-sample-01 PETRI — HEALTHY, FORCED-on-cut tier.** Operations from
`checks/cs.py:292`: the integer invariant product x·C and BFS
reachability over firing operations. The hunt read x·C=(0,0),
conservation on the 4 reachable markings, and deadlock-freedom on
that reachable cut, with route 2 confirming by column sums (0,0) plus
the finite sum-3 marking enumeration. Boundary probe marking (0,0)
refuses both transitions and sits outside the claim's reachable
domain cut, named as a probe rather than a witness.

**F-sample-02 DEMPSTER_SHAFER — HEALTHY, FORCED-on-cut tier.**
Operations from `checks/evidence.py:66`: Bel/Pl sums and Dempster
combine with 1/(1−K) normalization. The grid route read Bel≤Pl over
462 BPAs × 8 sets with no counterexample, and route 2 confirmed by
term-set inclusion on the construction cut. The vacuous interval
reads [0,1] on the proper nonempty A cut, with boundary probes
A=∅ → [0,0] and A=frame → [1,1] named as definitional degenerates.
Singleton recovery reads exact on its grid route, and the combine
boundary probes read admission at K=9999/10000 and refusal at K=1.

**F-sample-03 HISTORIES — CANCER, FORCED-on-cut tier.** Operations
from `checks/interp.py:80`: history operators C=P·U·P and the
16-pair decoherence functional. The surface route (U=identity, float
reproduction) reads all 12 off-diagonals zero with Born diagonals
9/25 and 16/25 on its cut. The billed-domain hunt over rational
rotations produced 24 exact nonzero off-diagonal readings, first
witness D=−144/625, over 256 witnessed readings. The plant (rotated
second-time basis on the U=identity cut) flipped with 4 nonzero
off-diagonals, so the hunt reads the invariant it prices.

**F-sample-04 POST_N — HEALTHY, FORCED-on-cut tier.** Operations
from `checks/logic.py:209` with the 15-law enumeration at
`carrierlib/finite.py:18`. At n=2 the cyclic NOT table, min/max
tables, and 15/15 law count match the classical tables on the
complete V2 enumeration cut, with designation and value readings
agreeing by route 2. Boundary probes cross the n=2 domain edge: at
n=3, v=1/2 the LNC value reading fails (min=1/2) while LEM holds
(max=1), and at n=4, v=1/3 both value readings fail — the split the
insight itself names on its cut.

**F-sample-05 ITO — HEALTHY, FORCED-on-cut tier for moments,
EMPIRICAL tier for the pathwise limit.** Operations from
`checks/math2.py:73`: increment simulation, quadratic variation,
martingale and isometry means. Route 1 reads exact discrete moments
for N in {1,2,10,2000}: E[QV]=1, Var_QV=2/N, martingale step gap 0,
isometry gap 0, each an exact Fraction identity on the discrete cut.
Route 2 reproduces the check's seeded Monte Carlo procedure (seed 6,
1500 paths): QV mean 1.0003 and martingale mean −0.0704, both inside
the 4-standard-error bounds on the empirical cut. The plant (W³−t
billed as martingale) flipped with exact step gap 3/20 at W=1/2.

**F-sample-06 EXTERIOR — HEALTHY, FORCED-on-cut tier.** Operations
from `checks/math1.py:272`: exterior derivative on polynomial
1-forms and Stokes on the unit square. Route 1 read d² coefficient 0
on the complete monomial basis of degree ≤3 (60 basis forms), which
by linearity decides polynomial forms on that cut, and route 2
confirmed on the check's seed-4 random form by the sympy procedure.
Stokes read exact on 3 rational polynomial pairs by monomial
integration. The Clairaut boundary probe f=xy(x²−y²)/(x²+y²) reads
f_xy(0,0)=−1 against f_yx(0,0)=1 in the pointwise-partials reading,
while the smooth d² operation refuses there — no reading on the
smooth billed cut, divergence named in the pointwise reading.

**F-sample-07 MODAL_GL — OPEN, FORCED-on-cut tier on finite frames,
OPEN tier on the unbounded billing.** Operations from
`checks/modal.py:67` with `carrierlib/finite.py:111`: validity over
filtered frames under every valuation. The finite hunt read
Löb-valid frames equal to transitive-irreflexive frames at each n≤4
(counts 1, 3, 19, 219 against frame totals 2, 16, 512, 65536), with
two evaluators agreeing on the n≤3 cut and a T counterexample
exhibited at n=1, empty successor set, valuation 0. The billed
"exactly" over all frames needs the infinite-frame operation: the
descending chain (ℕ,>) is transitive and irreflexive without being
conversely well-founded, and no finite hunt reads that cut. Missing
operation named: the Segerberg direction beyond finite frames.

**F-sample-08 MODAL_ATLAS — HEALTHY, FORCED-on-cut tier.**
Operations from `checks/process.py:131`: frame enumeration with six
filter predicates. Two independent enumerators (bitmask route and
pair-set route) read identical counts 530/69/34/8/353/23 on the
n=1..3 cut, over 3180 witnessed predicate readings. The plant
(GL filter without irreflexivity) flipped the count to 186, so the
filter invariant is read by the hunt.

**F-sample-09 L3 — HEALTHY, FORCED-on-cut tier.** Operation from
`checks/logic.py:48` with `checks/logic.py:10`: NOT v=1−v. The V3
table reads fixed points exactly {1/2} on the exhaustive cut, and
route 2 reads the sign of NOT(v)−v flipping across v=1/2 on boundary
probes (at-lo 1, mid 0, at-hi −1). The 3-cycle plant flipped by
removing the fixed point inside the V3 space.

**F-sample-10 FUZZY_LUK laws — HEALTHY, FORCED-on-cut tier.**
Operations from `checks/logic.py:132`: symbolic Max/Min readings of
the Łukasiewicz laws. Route 1 reads the linear identity v+(1−v)−1=0
as a linear form, deciding LNC and LEM on the whole [0,1] continuum
cut without a case split, and route 2 corroborates on a 21-point
exact rational grid. Boundary probes cross the a+b=1 threshold
(AND readings 0, 0, 1/4 below/on/above), and the (v,1−v) probe sits
exactly on that threshold for every v on the cut.

**F-sample-11 FUZZY_LUK unique — CANCER, FORCED-on-cut tier for the
rival witness.** The Łukasiewicz law clause reads HEALTHY in
F-sample-10 on its continuum cut. The uniqueness clause reads
CANCER on the literal billing cut by the Yager p=1/2 witness above,
over 462 witnessed family readings (11 candidates × 21 grid points
× 2 laws). Family readings: min, product, Hamacher p=2, Yager p=2
and p=4, and three ordinal sums each fail at least one law on the
grid cut, while Yager p=1/2 and p=1 keep both laws. The product
plant flipped, so the rival hunt reads law failure where it occurs.

## Findings inside the cited checks

Three coverage findings came out of the extraction pass, each priced
on its named cut. First, the singleton-recovery clause of
F-sample-02 is read by no operation in `checks/evidence.py:66` — the
cited check prices Bel≤Pl, the vacuous interval, and Zadeh combine,
while v2 priced singleton recovery directly on its grid route.
Second, that check's prose string bills conflict K=0.9998 while the
exact recompute reads K=9999/10000 on the Fraction route; the prose
number is not a billed claim, and the verdict is unchanged on its
cut. Third, the GL check at `checks/modal.py:67` prices the forced
direction and T failure on its finite cut, while the converse
direction of the insight's "exactly" billing is read by no operation
in the cited check; v2 priced the converse on the finite n≤4 cut
and left the unbounded direction OPEN with its route named.

## Sealed bars — readings with counts

- **V2-B1 CLOSED**: 12 sampled claims re-derived by the v1 procedure
  from the shipped carrier files (415 total records, 86
  equivalence-shaped, sample texts matching v1 on the reconciliation
  cut); each entry carries AST-anchored check citations from
  `extract_ops.py`, a hunt with witnessed count >0, and either a
  verdict or an OPEN reading with the missing operation named.
- **V2-B2 CLOSED**: the boundary generator in `boundary_probes.py`
  flipped 3 of 3 planted cancers that the surface-only scanner
  passes (denominator root, zero crossing, a+b threshold), and every
  framework entry carries generated boundary probes in its hunt
  record.
- **V2-B3 CLOSED**: the hostile arm passes both CANCER entries on
  their surface cuts, passes the OPEN entry on its finite surface
  cut, and re-verified v1's plants through v1's scanner (lazy PASS
  5 of 5 cancer plants, full scan CANCER on each, by the v1 bar
  procedure).
- **V2-B4 CLOSED**: counts read from the real carrier files (104
  carrier records, 145 check functions, 144 records with claim and
  check, each count >0 on the audit cut); the reorder plant parses
  invariant under the AST keyword route while the naive
  order-dependent parser flips, and the dropped-check-field plant
  flips the audit count 144 → 143.
- **V2-B5 CLOSED**: 12 of 12 entry plants flipped, each plant inside
  its entry's declared space and breaking the invariant the claim
  reads on its cut (plant readings in the results file).
- **V2-B6 CLOSED**: canonical results JSON identical from the lab
  directory and /tmp (sha256
  73288af0d9560ad14db0507f396facec971063a188de1b09b1513efe0ff1ecc3
  on both routes).
- **V2-B7 CLOSED**: every FORCED-on-cut tier entry carries two
  routes agreeing on its named cut (product emptiness vs matcher,
  BFS vs column sums, grid vs term inclusion, exact vs float surface
  route, designation vs value readings, moments vs Monte Carlo,
  monomial basis vs sympy, two frame enumerators, table vs sign
  probes, linear identity vs grid).
- **V2-B8 CLOSED**: the sentence guard in `sentence_guard_v2.py`
  read this report with risk-sentence and flag counts reported in
  the guard section below, on the guard's named procedure.

## Sentence guard reading

The guard procedure in `sentence_guard_v2.py` read 79 sentences in
this report, of which 50 carried risk language on the guard's named
pattern, with a final flag count of 0 after one flagged sentence was
restated with its probe procedure named (risk count > 0 on the guard
cut, so the reading is not vacuous).

## What stays OPEN, and closing routes

1. **F-sample-07 unbounded exactness — OPEN tier.** The finite cut
   (n≤4) reads closed by enumeration, while the billed "exactly"
   over all frames needs the infinite-frame operation named in the
   entry. Closing route: price the Segerberg characterization by a
   three-match external-formal-claim procedure (statement, proof,
   exposition matches priced separately), or restate the billing to
   finite frames on the enumerated cut.
2. **F-sample-11 isomorphism-scoped uniqueness — PRESUMED tier.**
   The literal billing reads CANCER by the rival witness, while
   uniqueness up to order-isomorphism among continuous nilpotent
   t-norms stays PRESUMED on the carrier's own breaks tier. Closing
   route: the same three-match procedure for Mostert-Shields, or a
   restated billing scoped to isomorphism on its named cut.
3. **Gloss sentences — UNDESIGNATED by the scan's V.** Interpretive
   sentences (the Liar's-home gloss, "bookkeeping, not physics",
   the soundness gloss) carry no operation set in the extraction
   record, so the scan names them outside its V rather than pricing
   them on a cut they do not state.

Verdict on the build: **PARTIAL CLOSURE** — the sealed bars read
closed with counts on their named cuts, 11 of 12 sampled claims are
decided (9 HEALTHY, 2 CANCER, each with witnessed counts and
flipping plants), and the remainder is one OPEN entry plus one
PRESUMED scoped reading, each with its closing route named.
