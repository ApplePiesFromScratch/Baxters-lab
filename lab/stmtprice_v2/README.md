# StmtPrice v2 — restatement draft (2026-12-13 evening)

Built proactively the evening of the torture test, ahead of the debrief's named
next step ("tomorrow I build to it"). This is a **draft for James's call**: v1
(`../stmtprice/`) is untouched, PL-LEAN is untouched, nothing here is adopted
until James says so.

## What v2 changes, kill by kill (TORTURE.md B1–B11)

- **Hunt where you read (B1/B3/B9).** The witness hunt runs over
  grid ∪ search ∪ finite_V — the same union the agreement reading is taken on.
  A split inside the grid or inside declared finite V now refuses.
- **Empty cut pays nothing (B2).** `finite_V=[]` tiers `THETA-empty-cut`.
- **V is stated (B4/B8).** A reading must be exactly `bool` or the `REFUSE`
  sentinel. NaN, floats, and int `1` are V-leaks: tier `THETA-V-leak`, leak
  named in the record, never a false REFUSED and never FORCED.
- **Refusal is a reading (B5).** `reading(fn)` turns ZeroDivisionError into
  REFUSE. Both-refuse is agreement; one-refuse is a splitting witness.
- **Materialise once (B6).** grid/search/finite_V are listed once; generators work.
- **One reading per input (B7).** Each predicate is evaluated once per distinct
  input and cached, so a stateful predicate cannot make a record contradict itself.
- **Distinct-input rate (B9).** Rate counts distinct grid inputs, not multiplicity.
- **Field-wise bills (B10/B10b).** `parse_bills` reads thms/defs/quot/axioms from
  the bill's own line only; thms=260 is 260.
- **Anchored audit (B11).** `audit_ok2` returns `PASS-anchored` only when the bill
  also matches a fresh recompile's audit text field-for-field; unanchored text
  reads `UNANCHORED`, never PASS.

## Check

`check_stmtprice2.py` — bars sealed in the header before the run. **15/15 PASS**,
every plant flips (hunt-gap, empty-pays, substring audit, end-only refusal).
Fuzz: 238 pairs vs brute force, 0 kills. Champion n=50 refused, witness 51.
v1 re-run inside the harness: still PASS 9/9.

Two bars were restated during the build, with their cases named in the header
(RIGOR 4): C5's witness is (-3,0) by hunt order, not (0,0) — SEARCH-ORDER again,
the bar was wrong about order, not refusal. C14's first predicate wrote
1/(1/x)==1, a different claim that splits at -5 legitimately; the hidden-refusal
claim is 1/(1/x)==x.

## Tier / open

EMPIRICAL for the Python mirror (one fuzz grammar, one seed). The Lean side of
v2 is not built: pricing the v2 audit discipline in Lean (anchored bills as a
Lean-side check) and the maxN=Nat.max bridge remain OPEN. Adoption — replacing
v1's mirror, and the PL-LEAN port — is James's call, resting.
