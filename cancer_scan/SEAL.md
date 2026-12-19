# SEAL — math cancer scan (sealed before any run, 2026-12-19)

Concept (James, 2026-12-19): math can get cancer. An asserted equivalence
propagates unchecked when priced by surface similarity (outputs agree on a
sample cut) while the operations underneath are incompatible; the system
then generates "proof" it is valid. The immune mechanism is generating
outputs undesignated in the system — here, operations outside the surface
cut, run exactly.

## Frame

- **V**: equivalence assertions. Each carries a claimed domain, surface
  evidence (two procedures agreeing on a named sample cut), and an
  operation set (operations each side admits, with domains).
- **G**: the scan. For each operation, hunt an exact counterexample inside
  the claimed domain: divergence of values, or refusal asymmetry
  (one side admits, the other refuses).
- **θ**: both-refuse is NO READING, never agreement. HEALTHY requires
  ≥1 witnessed point (both sides produced a reading), zero divergence
  across the hunt grid, and a complete operation set. OPEN when the
  operation set is incomplete or no reading was witnessed — OPEN is
  explicitly not proof of health. Counterexamples exact (Fraction /
  Gaussian-rational), never float-near.

## Verdicts

- **HEALTHY**: operations compatible on the claimed domain over the hunt
  grid, witness count named.
- **CANCER**: surface match + incompatible operation exhibited with an
  exact witness.
- **OPEN**: no incompatibility found within budget, or operation set
  incomplete.

## Hostile arm

A lazy scanner checking only surface samples. It is the disease: it must
pass the cancers. Both readings reported side by side.

## Sealed bars (conjunctive)

- **B1**: all five cancer plants read CANCER with exact witnesses:
  C1 sqrt(x²)=x, C2 ln(xy)=lnx+lny, C3 (a^b)^c=a^(bc),
  C5 sample-agreement-as-identity, C6 PL mix billed as "the Leibniz rule".
- **B2**: healthy plants H1 (0.999...=1) and H2 ((a+b)(a-b)=a²−b²) read
  HEALTHY — not CANCER, not OPEN.
- **B3**: hostile arm PASSes ≥4 of the 5 cancer plants (disease shown).
- **B4**: every CANCER verdict carries ≥1 exact witness.
- **B5**: no HEALTHY verdict with zero witnessed points.
- **B6**: H3 (PL pair product vs dual numbers, mechanism-identity
  billing) exhibits the division-domain witness in its reading; the
  verdict is whatever the scan finds — the witness must not be missed.
- **B7**: PL-LEAN entries cite audit/kernel evidence; propext and
  Quot.sound priced with both cuts named (definitional/computational vs
  kernel+axiom).
- **B8**: scanner verdicts identical when run from /tmp and from the
  lab directory.

## Budget

Classical corpus: ≤16 grid points per operation, ≤3 operations per
assertion, exact arithmetic only. PL-LEAN: full audit parse (617
declarations), sampled Eq/Iff statements, one Lean witness file.
Framework: equivalence-shaped claim sentences extracted from carrier
check docstrings, deterministic sample of 12, plus two exact-witness
entries (CL2, modal 530).

## What the scan cannot read (priced now, before the run)

Equivalences whose incompatibility needs operations outside the
enumerated set stay OPEN. The scan reads the operations it is handed;
it does not invent operation sets for prose claims. HEALTHY means
"no incompatibility found on this operation set over this grid" —
tier EMPIRICAL unless compatibility holds by construction
(ring identities, kernel replay), which is named per entry.

## Sealed file hashes (sha256)

- scanner.py: 24811e06ef24793d802bbfab3b325441c114e8bed51e3f72059ffafc646e3c6c
- corpus_lean.py: 26860c7655dd7ee2a3b67ead9d3c4433fffa77b5e9eac08822fcc6999e68caeb
- corpus_framework.py: 248d7ada55a9f96fa01fcaf18cecb4d24ed024eb8b9675b281ccec890dad0fb8

No checker edits after this seal to make a bar pass. Restatement only
with a case, recorded in the report.

## Restatements (case recorded, bars unmoved)

1. **H9 corpus datum** (2026-12-19, first run): H9 read CANCER because
   the corpus table f9 was mistyped ({0:1, 1:4, 2:9}, x² values) against
   g9 = x²+1 — the surface itself disagreed (lazy arm FAIL), so the
   entry as written asserted a false surface agreement. The scan caught
   the builder's own corpus error. f9 corrected to x²+1 values; H9 is
   not a sealed plant and no bar moved. scanner.py hash after
   restatement: be8d006b1c5afe0679a6550f58783f20c7c5fd3b45ce18bcb371483ebf14b7ee.
   All sealed bars B1–B6 re-verified true after the restatement; B8
   (identical verdicts from /tmp) verified on the restated file.
2. **Framework extraction widened** (2026-12-19, first run): docstring
   extraction found only 6 equivalence-shaped sentences; the 294 claims
   live as `dict(claim=...)` records in `carriers/carriers/*.py`, not
   prose. Extraction restated to carrier records (415 claim/insight
   records, 86 equivalence-shaped, deterministic sample 12). Coverage
   floor corrected to the declared cut; no bar moved.
   corpus_framework.py hash after restatement:
   b99413eced895fcdfcf2f6157c3bb7ab44ec2036a83d0a0e6ad8cf3fe4f0f713.
