# SEAL V2 — math cancer scan, framework operation extraction (sealed before any v2 run, 2026-12-19)

v1 (`SEAL.md`, `REPORT.md`) closed its instrument bars and left PARTIAL
CLOSURE: 12 sampled framework claims OPEN because their operations were
not enumerated, plus a named v2 route — an operation-extraction pass over
`carriers/carrierlib/checks/` and a boundary-probe generator. This seal
prices that route before any v2 check runs.

## Frame

- **V**: the 12 sampled equivalence-shaped framework claims from v1
  (`results_framework.json`, F-sample-00..11), each re-derived from the
  real carrier files in `~/workspace/james-repos/framework` (frozen,
  read-only; never edited). Each claim is split into operation-bearing
  clauses; non-equivalence gloss prose is named as outside the scan's V,
  never silently priced.
- **G**: (1) AST/text operation extraction anchored in real files — each
  claim's cited `check="..."` function in `carrierlib/checks/`, its
  helpers, and the operations those functions actually perform, cited
  file:line/function. (2) Exact incompatibility hunt per claim: run the
  extracted operations inside the billed domain, hunting divergence or
  refusal asymmetry, exact arithmetic (Fraction / symbolic / complete
  enumeration) wherever the operation set is enumerable. (3) A
  boundary-probe generator that mechanically proposes probes at refusal
  edges and domain boundaries (zero, negatives, empty/degenerate cases,
  thresholds, both sides of each boundary). (4) The hostile arm: a
  surface-only scanner pricing each entry by its check's own surface cut.
- **θ**: both-refuse is NO READING, never agreement. HEALTHY requires
  ≥1 witnessed point (both sides produced a reading), zero divergence
  over the hunt, a complete operation set on the billed domain cut, and
  a flipping plant. CANCER requires surface agreement plus an exact
  witness inside the billed domain. OPEN when the operation set cannot
  be enumerated within budget, with the missing operation named — OPEN
  is explicitly not proof of health. **Domain rule**: a domain exclusion
  scopes a claim only when it is definitional in the claim text or the
  carrier's V/G/θ record; an unstated restriction that appears only in
  the check's surface cut (a chosen parameter, a trivial case) does not
  scope the billing — operations beyond it are inside the billed domain
  and a divergence there is a witness. Degenerate cases excluded by the
  carrier's own definitions (e.g. a hypothesis set the BPA definition
  itself collapses) are boundary probes, named, not witnesses.

## Verdicts and tiers

- **HEALTHY**: operations compatible on the billed domain cut over the
  hunt, witnessed count named.
- **CANCER**: surface match + incompatible operation exhibited with an
  exact witness inside the billed domain.
- **OPEN**: operation set incomplete or incompatibility needs operations
  outside the enumerated set; missing operation and closing route named.
- Tiers: FORCED-on-cut (complete enumeration, symbolic identity, or
  exact witness recomputed), EMPIRICAL (finite grid / seeded Monte
  Carlo), CONDITIONAL (verdict differs by named cut), OPEN. A FORCED
  tier needs two independent routes agreeing on the cut.

## Sealed bars (conjunctive; witness-existence, never named witnesses)

- **V2-B1 (operation enumeration)**: the 12 sampled claims are re-derived
  deterministically from the real carrier files and reconcile with v1
  (same 12 claim texts; total record count and equivalence-shaped count
  recomputed from the shipped files, each > 0). Each of the 12 receives
  either (i) an operation set enumerated from its cited check code with
  ≥1 AST-anchored citation (file:line/function) and a hunt run over it,
  or (ii) OPEN with the missing operation named. No HEALTHY verdict with
  zero witnessed points (per-entry gate; the bar is the minimum over
  entries, not a mean). Every CANCER carries ≥1 exact witness.
- **V2-B2 (boundary-probe generator)**: the generator mechanically
  proposes probes from operation specs (denominators, domain bounds,
  thresholds, refusal edges) — not hand-listed per plant. For each
  framework entry with a boundary, probes land on both sides of that
  boundary (or on it and one side where the boundary point itself is
  the refusal). The generator flips ≥1 planted cancer that the
  surface-only scanner PASSes: the plant is inside the declared space,
  breaks the invariant the claim reads, and its surface cut agrees.
- **V2-B3 (hostile arm)**: the lazy surface-only scanner is re-run on
  every v2 entry and reported beside the full verdict. Every CANCER
  entry is lazy-PASS (surface agreement is part of the cancer reading).
  The v1 classical plants are re-verified through v1's own scanner:
  lazy PASSes ≥4 of 5 cancer plants and the full scan reads all 5
  CANCER (v1 bars B1/B3 still hold on the shipped v1 code).
- **V2-B4 (counts and parser audit)**: sampled = 12; record counts are
  read from the real carrier files (not hand-written test text) and
  each count > 0 before any equality counts as a pass. The record
  parser reads fields by name (AST keywords), independent of field
  order: a reorder plant built from a real record (check field moved
  before claim) parses to the same record, while a dropped-check-field
  plant flips the audit (record count with both fields drops and the
  audit refuses). An audit over zero records is a failed audit, never
  a pass.
- **V2-B5 (plants)**: every entry hunt carries ≥1 plant that stays
  inside the entry's declared space, breaks the invariant the claim
  reads, and flips the entry's reading. Conjunctive: all plants flip,
  or the non-flipping plant is recorded as a finding and the bar stays
  open. No checker is edited to make a plant flip; restatement only
  with a case, bars unmoved.
- **V2-B6 (parity)**: v2 verdicts (canonical JSON) are identical when
  run from the lab directory and from /tmp. Paths resolve from the
  script files, never cwd.
- **V2-B7 (two routes for FORCED)**: every entry tiered FORCED-on-cut
  is decided by two routes sharing no code path for the deciding
  quantity (e.g. symbolic identity vs exact grid; product-automaton
  emptiness vs bounded word enumeration; two independent frame
  enumerators; exact moments vs seeded Monte Carlo), agreeing on the
  named cut. Agreement is reported as agreement on the cut, never
  identity of mechanisms.
- **V2-B8 (sentence guard)**: `REPORT_V2.md` is run through a sentence
  guard before it ships. The guard's risk-sentence count must be > 0
  (a guard reading zero risk sentences is vacuous, never a pass), and
  every flagged sentence is restated with its cut/procedure named or
  the flag is carried openly. Guard numbers (risk sentences, flags)
  are reported. The guard is never edited to pass the report.

## Budget

Per entry: complete enumeration where the domain is finite and small
enough (finite value sets, frames n≤3, reachable markings, monomial
bases to a stated degree, BPA grids at a stated denominator); symbolic
identities where the domain is a continuum; exact rational witnesses
for divergences. Monte Carlo only as a second route beside exact
moments, seeded, with the seed named. Operation sets that quantify
over unbounded families (all frames, all continuous t-norms, all
smooth forms beyond a stated basis) are priced on the enumerable cut
and left OPEN beyond it with the missing operation named.

## What v2 cannot read (priced now, before the run)

A claim whose incompatibility, if any, needs operations outside the
extracted set stays OPEN. Uniqueness and exactness clauses quantifying
over unbounded families are not decided by finite hunts; finite hunts
price the finite cut only. Gloss prose with no operation set (interpretive
sentences) is outside V and stays unpriced, named per entry. HEALTHY
means "no incompatibility found on this operation set over this hunt,
with a flipping plant" — tiered per entry.

## Sealed file hashes (sha256, filled after code is written, before the run)

- extract_ops.py: 66fc5b938bd670236eafb71532b8defff5cda526c227b2612562e53b8ef42fba
- boundary_probes.py: 90971e1fb188deae5b0801f98bf89490b9b4f4423bc727469c0c660e7dfc3552
- scanner_v2.py: 7f220eea2356880b762c197dfea7f271f8b3e65a132fb501f5f28679a202f9a9
- sentence_guard_v2.py: 10a7cfe9ad8f7e49f5c65828369c1e5c5d9d00d68cffb94d827f73fdcf0bff3d

No checker edits after this seal to make a bar pass. Restatement only
with a case, recorded in the report.

## Restatements (case recorded, bars unmoved)

1. **Naive-parser plant format** (2026-12-19, first v2 run): V2-B4 read
   False because the naive order-dependent parser plant was built with
   `%r` (single-quoted strings) while the naive regex expects the
   double-quoted real carrier format — the plant never engaged, so
   `naive_order_parser_flips` read False on a plant that tested
   nothing. The plant builder now emits the real double-quoted format
   (`json.dumps`); the AST reorder-invariance and dropped-field
   readings were already true. Bar unmoved; no other bar read False.
   extract_ops.py hash after restatement:
   654eb3d8146dc9940b883c1190853e4112689189a633e521994b2b9370aea613.
2. **Probe constructions and the Yager rival** (2026-12-19, reading
   the first full run's detail): three artifact cases, bars unmoved.
   (i) The GL boundary probe's chain frame omitted the transitive
   0->2 edge, so it read Lob-invalid on a frame that was not
   GL-shaped; probe rebuilt with the transitive closure. (ii) The
   Post n=3 probe text printed a hardcoded "!= 1" beside a reading of
   1; probe readings now compute both comparisons and add the n=4
   interior witness. (iii) The fuzzy-uniqueness hunt's own family
   reading showed Yager p=1/2 keeping both laws, while the entry
   logic billed OPEN and its probe text misprinted the rival as
   failing. The hunt now prices the rival exactly (squared-sum
   identity; T(3/4,3/4)=0 vs Lukasiewicz 1/2) and the literal
   uniqueness billing reads by its witness. scanner_v2.py hash after
   restatement:
   028717be99aaf07f24213e79c126c7dd5d9d67ffb53b85e6433801e571fa0763.
