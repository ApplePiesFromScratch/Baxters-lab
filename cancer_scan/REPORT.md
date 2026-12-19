# Math cancer scan — report (2026-12-19)

James's concept, built and run: math can get cancer. An asserted
equivalence propagates unchecked when it is priced by surface similarity
— outputs agree on a sample cut — while the operations underneath are
incompatible. The system then generates "proof" it is valid. The immune
mechanism is generating outputs undesignated in the system: here,
operations outside the surface cut, run exactly, so the leak shows.

The scan in one line: for every claimed A = B, don't just check that the
outputs match — run the operations each side admits, inside the claimed
domain, and hunt for one where they diverge or where one side refuses
and the other admits. Both-refuse is no reading, never agreement.
Verdicts: **HEALTHY** (operations compatible on the claimed domain over
the hunt grid), **CANCER** (surface match + incompatible operation
exhibited with an exact witness), **OPEN** (no incompatibility found
within budget — explicitly not proof of health).

Seal: `SEAL.md` (bars sealed before any run; two restatements recorded
with cases, bars unmoved). Code: `scanner.py`, `corpus_lean.py`,
`corpus_framework.py`. Results: `results_classical.json`,
`results_lean.json`, `results_framework.json`.

## Sealed bars — all closed

- **B1 CLOSED**: all five cancer plants read CANCER with exact witnesses.
- **B2 CLOSED**: healthy plants 0.999...=1 and (a+b)(a−b)=a²−b² read HEALTHY.
- **B3 CLOSED**: the hostile arm (surface samples only — the disease)
  PASSed **5 of 5** cancer plants. The lazy scanner is exactly the
  cell's surface-similarity pricing: it cannot see a single cancer in
  this corpus. The full scan caught all five by operations.
- **B4 CLOSED**: every CANCER verdict carries an exact witness
  (Fraction / Gaussian-rational arithmetic, no float-near calls).
- **B5 CLOSED**: no HEALTHY verdict with zero witnessed points.
- **B6 CLOSED**: the PL-vs-dual-numbers entry exhibits its division
  witness (below).
- **B7 CLOSED**: PL-LEAN entries cite audit/kernel evidence; propext
  and Quot.sound priced with both cuts named; a Lean witness file ran
  under the repo toolchain (`witness_axioms.lean`, exit 0:
  propext_witness depends on [propext], quot_witness on [Quot.sound]).
- **B8 CLOSED**: identical verdicts from /tmp and the lab directory.

One restatement is itself a finding: the first run read CANCER on H9
because my own corpus table was mistyped (x² values against x²+1). The
scan caught its builder's error before it caught anything else. The
immune system works on the hand that built it.

## Corpus 1 — classical asserted equivalences (25 entries)

**14 CANCER, 9 HEALTHY, 2 OPEN.** The lazy scanner passed all 14 cancers.

Cancers, each with its exact witness (the leak):

| Entry | Billed equivalence | Witness |
|---|---|---|
| C1 | sqrt(x²)=x over ℝ | x=−3: 3 vs −3 |
| C2 | ln(xy)=lnx+lny (principal branch) | x=y=−1: arg 0 vs arg 2π |
| C3 | (a^b)^c=a^(bc) | a=−1,b=2,c=½: 1 vs −1 |
| C4 | (x²−1)/(x−1)=x+1 as functions | x=1: REFUSED (0/0) vs 2 |
| C5 | f=g billed from samples {0,1,2,3} | x=4: 16 vs 40 |
| C6 | PL mix IS "the Leibniz rule" | du=dv=1: corner term 2 vs 3 |
| C7 | 1/(1−x)=1+x+x²+… as functions | x=2: −1 vs divergence refusal |
| C8 | (a+b)²=a²+b² | a=b=1: 4 vs 2 |
| C9 | x/x=1 over ℝ | x=0: REFUSED vs 1 |
| C10 | AB=BA billed from diagonal samples | M1M2=[[1,0],[0,0]] vs M2M1=[[0,0],[0,1]] |
| C11 | e^(ln x)=x over ℝ | x=−1: REFUSED vs −1 |
| C12 | sqrt(ab)=sqrt(a)sqrt(b) over ℂ | a=b=−1: 1 vs −1 |
| C13 | sin(1/x)→0 billed from samples 1/(nπ) | x=2/π: exact reading 1 vs billed 0 |
| H3 | PL pair product IS dual-number arithmetic | division at G=(0,1): PL rate 3 vs dual REFUSED |

C5 is the spotcheck shape — sample agreement billed as identity — and C6
is James's case: the PL mix and the Leibniz rule agree on first-order
outputs, so the classical name got billed as mechanism identity. The
second-order operation separates them: Leibniz drops the corner term
du·dv, the exact pair product keeps it (Itô's dXdY is the receipt the
classical rule had to re-admit). Output equivalence, mechanism
divergence — the cancer is in the naming.

**H3, the genuine test case, priced as found:** PL pair multiplication
and dual-number multiplication agree operation-for-operation (ac, ad+bc)
— that part is healthy. Division is where the mechanisms part: PL rate
division rate(P,G)=P.r/G.r admits G=(0,1) and returns the scalar 3;
dual-number division refuses (its value component is 0) and, where it
admits, returns a pair, not a scalar rate. So "PL pair product is
dual-number arithmetic" reads CANCER as a mechanism-identity billing,
HEALTHY as a multiplication-output equivalence. The scan prices the
billing, not the resemblance.

Healthy (operations compatible, witness counts in results file):
0.999...=1 (limit operation priced: gap exactly 10⁻ⁿ), (a+b)(a−b)=a²−b²,
cos²+sin²=1 on the exact Pythagorean cut, (x+1)²=x²+2x+1,
gcd·lcm=ab, (AB)ᵀ=BᵀAᵀ, a^(m+n)=a^m·a^n for integer exponents
(contrast C3: same law, fractional exponents, cancer),
finite-domain extensionality with complete enumeration, 1/3+1/3+1/3=1.

OPEN: the RH-shaped equivalence and the P=NP formulation equivalence —
operation sets not enumerable within budget. OPEN is not health; it is
the scan declining to bill what it cannot read.

## Corpus 2 — PL-LEAN (frozen repo, read-only; branch bace9d3)

Audit parsed fresh: **626 declarations, 591 with axioms=[]**,
27 propext-only (25 generated injEq + 2 Plants), 3 Quot.sound rows
(all in Plants.Core), **0 Classical.choice rows**. James's own proofs
remain axiom-free on this cut; the audit cut moved from 617 (206bb7e)
to 626 (bace9d3, StmtPrice port) — named here so counts reconcile.

- **propext** — CANCER on the definitional/computational cut, HEALTHY
  on the kernel+axiom cut, tier CONDITIONAL. Surface: logical
  equivalence. Witness (Lean-verified): `True = (0=0)` holds by
  propext; `rfl` refuses it definitionally; cast along the equality
  does not reduce. The equivalence bills logical sameness as term
  identity, and the computational operations underneath diverge.
  James's axiom-free discipline is the immune response to exactly this.
- **Quot.sound** — same pricing shape. `Quot.mk r 1 = Quot.mk r 2`
  from `h : r 1 2`; no operation recovers h from the equality. The
  identification is real on the kernel cut and opaque on the
  computational cut. quot=0 across James's own declarations.
- **The 25 injEq declarations** — CANCER on the definitional cut,
  HEALTHY on the kernel+propext cut. The telling detail: every injEq
  carries axioms=[propext] while its .inj twin carries axioms=[].
  The injectivity content is available axiom-free; only the
  Prop-equality billing — (mk a = mk b) = (a = b) as an equality of
  Props — needs propext. Generated by Lean, not James's proofs.
- **Sampled Eq theorems (8)** — HEALTHY, FORCED-on-cut (kernel
  replay): axioms=[], substitution compatible in all contexts by
  kernel construction.
- **Sampled Iff theorems (5)** — HEALTHY as billed: equivalence kept
  at equivalence level (Iff.mp/mpr admitted, Eq transport not). An
  Eq reading of any of them would be the L1 cancer; none bills it.

## Corpus 3 — framework claims (frozen repo, read-only)

415 claim/insight records extracted from carrier records; 86
equivalence-shaped; deterministic sample of 12 priced, plus two
exact-witness entries.

- **F-CL2 — CANCER, FORCED-on-cut.** "Demanding an involutive NOT with
  no fixed point forces V={0,1} uniquely" (unscoped billing). Witness
  recomputed in this run: V={0,1,2,3}, NOT swapping pairs — involutive
  and fixed-point-free. The construction-scoped reading is healthy;
  the unscoped forcing billing is the cancer. The corrected sentence
  still waits for James/Claude (repo frozen).
- **F-MODAL-530 — HEALTHY, FORCED-on-cut.** 530 = 2+16+512 exact,
  procedure named. (The 585 figure in 10 framework files remains a
  frozen count no procedure returns — priced in prior work, not this
  entry.)
- **12 sampled equivalence-shaped claims — OPEN.** Their operations
  live in the carrier check code; enumerating them per claim is the
  closing route (below). OPEN here means the scan read the claim text
  and declined to bill health it could not price — the honest refusal.

## The scan priced against itself

What the scan reads: asserted equivalences whose operation sets can be
enumerated exactly within budget. What it cannot read: prose claims
whose operations live in unenumerated code or unbounded domains —
those stay OPEN, and the scan says so rather than passing them (the
lazy arm passes them; that is the disease, demonstrated). HEALTHY is
tiered EMPIRICAL over the hunt grid unless compatibility holds by
construction (ring identities, kernel replay), named per entry. The
scan's own θ: both-refuse is no reading; a HEALTHY with zero witnessed
points is refused by construction (B5).

## What stays OPEN, and closing routes

1. **Framework sample (12 OPEN)** — closing route: enumerate each
   sampled claim's operations from its cited check function and hunt.
   The checks exist and run; the scan needs an operation-extraction
   pass over `carrierlib/checks/`.
2. **RH / P=NP entries (OPEN)** — closing route: none within finite
   budget; they stay OPEN by construction. Named so nobody bills the
   scan's silence as health.
3. **propext/Quot.sound pricing (CONDITIONAL)** — the verdict is
   cut-relative by design. Closing route for a single-cut verdict:
   James rules which cut (definitional/computational vs kernel+axiom)
   the lab bills as primary. The scan's reading: his axiom-free
   discipline already answers it in practice.
4. **General operation invention** — the scan hunts operations it is
   handed. A v2 that proposes operations (boundary probes: zero,
   negatives, refusal edges) mechanically would widen coverage; the
   classical corpus's cancers were all found at boundaries, which is
   evidence the boundary-probe generator is the right v2.

Verdict on the build: **PARTIAL CLOSURE** — the instrument is closed
(all sealed bars met, three corpora scanned, hostile arm priced);
the framework corpus's operation enumeration and the v2 boundary-probe
generator remain open, with routes named.
