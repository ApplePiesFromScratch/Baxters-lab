# Rigor check: "Demanding an involutive NOT with no fixed point forces V={0,1} uniquely"

James's request, 2026-12-17. Seal committed before enumeration
(`lab/involutive_not/SEAL.md`, commit 2943fd2). Instrument:
`lab/involutive_not/check_not.py`, exact enumeration, all counts
computed in this run.

## Layman's summary

The sentence is false as stated, and the counterexample is small
enough to hold in one hand: take four values {0,1,2,3} and let NOT
swap 0 with 1 and 2 with 3. NOT applied twice returns every value,
and no value maps to itself. Both demands are met, and V has four
elements, not two. What the two demands actually force is weaker
and still interesting: the values must pair up, so a finite V must
have even size at least 2. To force exactly two values you need an
extra premise the sentence never names — for example, that the
values form a single chain (totally ordered) AND that "v AND NOT v"
always bottoms out at 0. On a chain, that combination leaves room
for only 0 and 1. The sentence as written promoted a construction
choice (the classical carrier was built with two values) into a
forcing theorem. The repair below keeps the true part and names
the extra premise that buys the rest.

## Provenance (verified this run)

- Repo: **framework** (github.com/ApplePiesFromScratch/framework),
  7 commits on origin/main. First commit `d84f37c` — "framework:
  the kernel, the carrier library, logic and arithmetic from one
  operator, and the teaching material" — brought kernel, carrier
  library and teaching material together, as James's note said.
- The sentence sits verbatim in four places, confirmed by grep:
  - `carriers/CATALOG.md` line 19
  - `kernel/carriersets/CATALOG.md` line 19
  - `carriers/carriers/propositional.py` line 9 (the `insight=`
    field of carrier CL2, Classical Logic)
  - `kernel/carriersets/carriers/propositional.py` line 9
- The carrier as the repo states it: V = {0,1}, G = NOT v=1-v,
  AND=product/min, OR=max, IMP=max(1-a,b); theta = 1.0, only full
  truth designated. The catalog is rendered from the code by
  `tools/render_catalog.py`, so the two catalog lines and the two
  code lines are one text with two renderings, not four independent
  claims.

## The claim priced

V/G/theta of the claim as stated: V is any value set; G is a single
unary map NOT with NOT(NOT x)=x for all x and NOT x != x for all x;
theta is the demand that both hold everywhere. No order, no AND/OR,
no designation is named in the sentence.

Word-cost: "forces" claims the conclusion follows from the named
premises alone; "uniquely" claims no other V qualifies. Both words
do heavy work, and neither is paid for by the premises named.

## B1 — Counterexample hunt: claim REFUTED as stated

Fixed-point-free involutions by cardinality, exhaustive enumeration:
n=1: 0, n=2: 1, n=3: 0, n=4: 3, n=5: 0, n=6: 15, n=7: 0, n=8: 105.

Explicit counterexamples, each checked by the exhaustive enumeration in `check_not.py` (run this session, output quoted below):
- V={0,1,2,3}, NOT=(1,0,3,2): involutive and fixed-point-free.
- V={0, 1/4, 3/4, 1} with NOT v=1-v: closed under NOT, involutive,
  fixed-point-free. Even the arithmetic form 1-v does not force two
  values; it only forbids the midpoint 1/2.
- Infinite: the integers with NOT(n)=n+1 for even n, n-1 for odd n;
  checked by `check_not.py` on -1000..1000, and the construction is uniform.

What the two demands DO force (FORCED-on-cut, proof by pairing):
every orbit {x, NOT x} has exactly two elements, so V partitions
into pairs; finite V has even cardinality >= 2. That is the whole
of the forcing. Plants (B4) all flip correctly: an involution with
a fixed point is refused, a non-involutive fixed-point-free map is
refused, odd cardinalities yield zero.

## B2 — Premise pricing: what extra premise would buy uniqueness?

Each candidate checked mechanically (n<=8 exhaustive where finite):

- **Antitone on a chain** (NOT reverses a total order): chain
  reversal is involutive and fixed-point-free at every even n
  (4, 6, 8 all pass). Forces even cardinality only. Does not force 2.
- **Boolean algebra** (bounded distributive lattice, NOT = unique
  complement): complement is involutive and fixed-point-free at
  |V| = 2, 4, 8, and LNC/LEM hold as value identities at all three
  sizes. Forces Boolean structure, not |V|=2. (In any Boolean
  algebra a = NOT a would give a = a AND NOT a = 0 and
  a = a OR NOT a = 1, so 0=1; fixed-point-freeness is free.)
- **Designation bivalence** (NOT swaps designated/undesignated):
  on the 4-element Boolean algebra, designated sets {1,a} and {1,b}
  both satisfy the swap. Does not force 2.
- **Chain + LNC/LEM value identities** (AND=min, OR=max,
  min(v, NOT v)=0 and max(v, NOT v)=top for all v): holds only at
  n=2. At n=4 the reversal gives min(1,2)=1, not 0. Forces 2.

## B3 — Minimal forcing set found

**Chain (total order) + LNC as a value identity** forces |V|=2.
Mechanical check: among ALL fixed-point-free involutions on a chain
of n=2..8 (not only the reversal), exactly one at n=2 satisfies
min(v, NOT v)=0 for all v, and none at n=3..8. Proof sketch: on a
chain, min(v, NOT v)=0 means v=0 or NOT v=0 for every v. NOT is
injective (involutions are bijections), so NOT v=0 holds for at
most one v, namely NOT 0. Every other v must be 0 itself — so V has
at most two elements, and fixed-point-freeness gives exactly two.
LEM is not even needed; chain + LNC suffices. Dropping the chain
admits the 4-element Boolean algebra; dropping LNC admits the
4-chain reversal. Both premises are load-bearing.

## The recent lessons, applied

- **Output promoted to primitive.** The procedure that produced the
  sentence is visible in the repo: the CL2 carrier was constructed
  with V={0,1}, its checks enumerate {0,1} (`cl2_signature`,
  `cl2_no_fixed_point` both quantify over V2=(0,1) only), and the
  insight prose then promoted that construction choice into a
  forcing claim about all value sets. A reading of the built carrier
  was billed as a theorem about every carrier.
- **Output equivalence is not totality.** On the CL2 cut the
  sentence's conclusion holds by construction — V is {0,1} because
  the carrier declares it. That agreement on one cut was read as
  identity of mechanisms: "demanding" (a premise about NOT) was
  treated as interchangeable with "declaring" (the carrier's V).
- **Premise-use.** The sentence's "demanding" uses only involution
  and fixed-point-freeness. The premises that actually force
  uniqueness in the classical setting — total order and LNC as a
  value identity, both present in CL2's G (min/max on a 2-chain) —
  are never named, so the claim's conclusion does not follow from
  the premises its grammar spends.
- **Coverage floor.** The repo's own verifier is honest about this
  gap: `library_verify.py` passes (exit 0, chain 112 sealed) while
  explicitly NOT claiming "that a carrier's insight prose is itself
  verified — the checks decide the Forces/Breaks tables; the prose
  is commentary." The sentence lives in `insight=` prose, which no
  check enumerates, and no check in the suite tests any |V|>2
  involutive carrier against it. The coverage floor of the check
  suite does not cover the insight prose's claims.
- **Both-refuse discipline.** Not applicable as a reading here; the
  relevant refusal is the checker's: plants with a fixed point or
  without involution are refused, and those refusals are reported
  as refusals, not scored as agreement.

## Verdict (tiered)

- As stated, over all value sets: **REFUTED** — counterexample
  V={0,1,2,3} with NOT=(1,0,3,2), verified mechanically.
- On the CL2 carrier's declared cut: true by construction, hence
  **vacuous as a forcing claim** — the carrier declares V={0,1};
  nothing is forced.
- What is forced by the two named demands alone: **FORCED-on-cut**
  — V partitions into NOT-pairs; finite V has even cardinality
  >= 2.
- With chain + LNC (value identity) added: **FORCED-on-cut** —
  |V|=2 uniquely (up to isomorphism), proof sketch above, verified
  mechanically for n<=8.

## Proposed corrected sentence (for James/Claude to apply; repo not edited)

Replace the insight sentence in `carriers/carriers/propositional.py`
and `kernel/carriersets/carriers/propositional.py` (catalogs
re-render from code) with:

"An involutive NOT with no fixed point forces the values to pair
up — finite V has even size at least 2 — but not two values alone:
{0,1,2,3} with NOT swapping 0<->1 and 2<->3 meets both demands.
What forces V={0,1} is the chain plus LNC: on a total order,
min(v, NOT v)=0 for every v leaves room for only 0 and 1. LNC and
LEM then follow by arithmetic — consequences of the carrier, not
axioms. Complete commitment on every proposition, no gradations
without information loss."

Optionally, promote the corrected claim into `forces=` with a check
(e.g. `cl2_pairing`: enumerate fixed-point-free involutions at
n=4 and chain+LNC at n=2..6), so the insight prose's successor is
machine-decided rather than commentary. The check is a dozen lines
against the existing enumerator style; `check_not.py` in this lab
is a working draft of it.

## Honest limits

Enumeration is exhaustive to n=8; the pairing argument and the
chain+LNC proof sketch are general, so the verdicts do not rest on
the enumeration bound. Infinite counterexamples are given by
uniform constructions, verified on finite windows. No claim is made
about premise sets outside the natural candidates priced here.

## Correction (James, 2026-12-17): LNC is an output, it cannot force
James: "I know I built it that way. The claim was on the construction
under those definitions. LNC is an output it cant force."

Re-pricing: the report's "minimal forcing set: chain + LNC as value
identity" treated LNC as a premise available to do forcing work. In
the framework's own terms that is backwards: LNC (min(v, not-v)=0
read as a law) is an OUTPUT of the construction — a reading produced
by CL2's built structure — not a premise that can be demanded to
force anything. An output cannot force; only the construction's
definitions (its G: the chain order, AND=min, OR=max, NOT v=1-v as
built) carry forcing weight, and they carry it by construction, on
that cut.

Corrected verdict shape:
- As a free-standing mathematical claim ("demanding involutive +
  fixed-point-free forces V={0,1} uniquely"): REFUTED, as reported.
  The counterexamples stand.
- As a claim scoped to the construction under its definitions: the
  uniqueness is a property of how CL2 was built — its G was chosen
  so that the only involutive fixed-point-free NOT the construction
  admits lives on {0,1}. That is true by construction and honest
  only when scoped that way. The sentence's flaw is scope: it bills
  a construction-scoped reading in unscoped forcing language.
- LNC's role: output, never premise. Any restated sentence must not
  list LNC among the demands. The demands that scope the claim are
  the construction's definitions themselves.

Proposed corrected sentence (revised): "Under this construction's
definitions (chain order, AND=min, OR=max), the involutive
fixed-point-free NOT the carrier admits is v -> 1-v on V={0,1};
involutive + fixed-point-free alone force only even cardinality —
uniqueness here is by construction, and LNC reads off as an output."
