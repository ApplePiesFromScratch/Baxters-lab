# StmtPrice torture — 2026-12-13

James's instruction: "Test the shit out of it." Goal: find where StmtPrice lies, leaks, or
can be fooled. A checker bug found is a win. Bars were sealed before runs (headers of
`check_torture.py` and `StmtPriceTorture.lean`); failures kept, never loosened.

**Headline: 12 kills.** Under well-formed use (search covering the brute-force range) the
mirror's discipline held on all 238 fuzz pairs. Every kill lives at a coverage or semantics
edge: the witness hunt only looks in `search`, an empty cut pays FORCED, refusal has no
reading in the mirror, and the original audit check is substring soup over unanchored text.
Harness: `check_torture.py` PASS (all plants flip; kills are findings against StmtPrice,
each brute-force verified). Original `check_stmtprice.py` still PASS 9/9.

## F1 FUZZ — V=Z/Q inputs, G=price_pair vs brute force, θ=K1..K6

238 pairs (poly-zero scale/perturb deg≤3, abs forms, binary max/min/div/sq forms;
wide grid ints −60..60 + fractions /2,/3,/4; binary tuples ±12²).
Verdicts: THETA 121, FORCED-on-cut 65, REFUSED 52. **Kills: 0** on K1–K6 as sealed —
when `search` covers the brute range and predicates are pure bool/Fraction readings,
price_pair agrees with brute force everywhere. Tier: EMPIRICAL (one grammar, one seed).

Plant: `broken_price_pair` tiers FORCED on the plant pair; brute witness −1 catches it. Flips.

### F1b targeted reproducers — 9 kills (smallest reproducers, all verified)

| # | Kill | Reproducer | Reading |
|---|------|-----------|---------|
| B1 | grid split ignored | `price_pair(P,Q,[2],[0,1])` → THETA, witness None, agree_grid=False | witness hunted only in `search`; a split inside the grid never refuses. Tier name lies (K5) |
| B2 | empty cut pays | `finite_V=[]` → FORCED-on-cut, rate=None, grid_n=0 | vacuous exhaustion: `all([])` is True, so identity is paid on no inputs |
| B3 | finite-V split not refused | `finite_V=[0,1,2], search=[0,1]` → THETA | witness 2 sits inside declared V, never hunted there; falls through to THETA instead of REFUSED |
| B4 | NaN self-pair refused | `price_pair(f,f)` f→NaN → REFUSED witness 0 | identical statements refused (NaN≠NaN). Floats leave kernel V; the mirror admits them — V-leak |
| B5 | refusal crash | naive `Fraction(a,b)*b==a` at b=0 → ZeroDivisionError | mirror has no REFUSE reading; PLC.Div pays this in Lean (hidden_refusal axiom-free), the mirror crashes |
| B6 | generator crash | generator grid → TypeError (len()) | grid iterated twice (agree + rate) plus `len()`; one-shot iterables break it |
| B7 | stateful inconsistency | Flip predicate → agree_grid=False **and** rate=1 in one record | predicate re-called per phase; purity assumed, never guarded; record contradicts itself |
| B8 | int/bool conflation | `lambda a: 1` vs `lambda a: True` → FORCED-on-cut | Python `==` conflates readings 1 and True; mirror V never stated as bool |
| B9 | duplicate rate | grid [0,0,0,2] → rate 3/4 (distinct-input rate 1/2), tier THETA | rate counts multiplicity; grid split at 2 ignored (B1 again) |

Root pattern B1/B3/B9: **HUNT-GAP** — the hunt's domain is `search` alone; grid and
finite_V are read for agreement but never hunted. Plants: B1 flips when the witness enters
`search` (REFUSED, witness 2); B2 flips with finite_V=[2] (THETA); B4 flips with a bool
self-pair (FORCED-on-cut).

Proposed fixes (not applied — parent/James call; RIGOR 4 says restate with the case, and
these kills are the cases): hunt witness over grid ∪ search ∪ finite_V; refuse empty
finite_V (THETA, rate None is not a reading); materialise grid/search/finite_V to lists
once and evaluate each predicate once per input (cache readings); state V as
bool-or-REFUSE readings and refuse other return types (floats leave V); rate over
distinct inputs.

## F2 GRID-AGREEMENT CHAMPIONS — V=Z, G=prod(x−k)==0 vs True

n=1..8,12,20,30,50: every champion tiers REFUSED with witness n+1 under canonical order
0,1,2,… (derivation: prod_{k=0..n}(n+1−k)=(n+1)!≠0), rate exactly 1 on the grid.
Grid-only search stays THETA for every n — search never promotes. Largest champion run:
**51 grid points at rate 1, identity false, witness 51.** Plant: broken checker tiers
FORCED on n=8. Flips. Tier: FORCED-on-cut per n as run (witness exhibited), EMPIRICAL
for "champions exist at every n" beyond the run (the factorial derivation covers all n,
so this is one derivation away from FORCED; recorded EMPIRICAL as run).

Fermat pair (x⁴%5==1) vs (x%5≠0): no witness in [−500,500], stays THETA — identity is
true over Z but search cannot pay it. FORCED-on-cut only on the declared residue cut
{0..4}; the step residues→Z needs a periodicity lemma the mirror does not carry (OPEN).
FLT pair (x⁵−x)%5==0 vs True: rate 1 on 1001 points, identity true, still THETA.
Contrast is the lesson: rate-1 agreement on 1001 points and rate-1 on 51 points are the
same reading; one identity is true, one false; only the witness hunt + cut declaration
separate them, and the hunt's domain is exactly where B1/B3 bite.

## F3 PRICE RACE — V=PLC.Z/Nat, G=Price bills (proper parser + recompile anchor)

Same claim, different forms, bills from `torture_lean_audit.txt` (reproduced on recompile):

| theorem | form/route | thms | defs | quot | axioms |
|---|---|---:|---:|---:|---|
| sq_add_lemmas | (a+b)² expansion via Z ring lemmas | 19 | 48 | 0 | [] |
| sq_add_comp | same claim via components + plring reflection | 61 | 185 | 0 | [] |
| sq_add_B | commuted form (a²+b²)+(ab+ba) | 21 | 48 | 0 | [] |
| equiv_sqAB | Iff between form A and form B statements | 22 | 50 | 0 | [] |
| maxN_add_minN | max+min=a+b, own recursion + induction | 10 | 34 | 0 | [] |
| max_add_min_core | same reading, core Nat.max/min lemmas | 73 | 110 | 0 | **[propext]** |
| double_pointwise | ∀a, a+a=2a | 14 | 40 | 0 | [] |
| double_funext | (fun a=>a+a)=(fun a=>2a) | 16 | 41 | 3 | **[Quot.sound]** |
| refl_iff_true | (∀a,a=a)↔True | 2 | 1 | 0 | [] |
| refl_propext | (∀a,a=a)=True | 3 | 1 | 0 | **[propext]** |
| quot_plant | Quot.mk 2 = Quot.mk 4 (mod 2) | 35 | 91 | 2 | **[Quot.sound]** |
| weigh_diff_sq | weigh form of a²−b²=(a+b)(a−b) | 60 | 187 | 0 | [] |
| pair_diff_sq_refused | pair-equality form refused, witness a=b=one (⟨2,2⟩≠⟨1,1⟩) | 9 | 64 | 0 | [] |
| PLC.GD.hidden_refusal | 1/(1/0) per-node refusal (PL-LEAN) | 13 | 100 | 0 | [] |

**Price of the step, measured:** sq_add by components costs **42 more thms / 137 more
defs** than by Z lemmas (61/185 vs 19/48) for the identical claim — the reflection route
bills the Ring machinery. Core max/min costs **63 more thms** than own recursion (73 vs
10) **and** carries propext — PLC.Nat's header warning (core lemmas via eq_self) is a
measured bill, not a slogan. Function equality vs pointwise: +2 thms, +3 quot, and
Quot.sound (funext is Quot-funded in Lean core). Prop equality vs Iff: +1 thm and
propext. The weigh/pair split is priced too: weigh_diff_sq holds (60 thms via plring);
the pair-equality form is false and its refusal costs 9 thms. Tier: FORCED-on-cut
(kernel-checked bills, reproduced on recompile).

My own slip, kept: first weigh_diff_sq `show` wrote (neg (b*b)).n with the un-swapped
component — neg swaps p/n. The defeq check refused it; corrected with the a=b=one
component check (2+1=1+2). SIGN-SLIP family, caught by the checker this time.

## F4 AXIOM PLANTS — 3 kills, all in the audit layer

- B10: `check_stmtprice.py`'s `audit_ok` is substring soup: an equiv bill doctored to
  thms=999, quot=7 passes if a decoy line carries "thms=26" and "quot=0" substrings.
- B10b: thms=260 passes ("thms=26" ⊂ "thms=260").
- B11: any text-only parser is fooled by doctored axioms=[] on the propext plant —
  audit text is unanchored (RIGOR 9: anchor the ledger outside itself).

Fixes demonstrated in the harness: proper line parser (fields read from the equiv line
only) catches B10/B10b; recompile anchor (fresh `lean` run, BILL lines compared) catches
B11 and reproduces both genuine audits exactly. Plants all flip. Tier: FORCED-on-cut
for the anchor as run (two recompiles, bills identical).

## F5 REFUSAL SEMANTICS — V=Q+REFUSE, G=per-node refusal predicates

- (a/b)*b vs a: REFUSED, witness (0,0) — P refuses at b=0, Q reads True; refusal
  asymmetry is the witness. Conditional FORCED-on-cut on the b≠0 cut (600 tuples).
- 1/(1/x) vs True: REFUSED witness 0 (hidden refusal, per-node).
- 1/(1/x) vs (x*x)/x: agree everywhere including both-refuse at 0 → THETA unbounded,
  FORCED-on-cut {−5..5}. Both-refuse is agreement, priced correctly.
- Plant: end-only refusal (refuse reads as 0) flips the hidden-refusal verdict to THETA
  with no witness — per-node refusal is load-bearing. Flips.
- The mirror only achieves this with REFUSE-sentinel predicates written by hand; naive
  division crashes (B5). Lean side already pays it: PLC.GD.hidden_refusal axiom-free.
Tier: FORCED-on-cut for the finite-cut verdicts; EMPIRICAL for unbounded THETA readings.

## F6 ORIGINAL

`check_stmtprice.py` re-run inside the harness: **PASS 9/9**, unchanged. Its check 6
(audit) is the weak layer B10/B11 indict — the 9/9 stands as run, the audit_ok bar is
what torture killed.

## What did not run / OPEN

- maxN = Nat.max bridge theorem not proved: own-route and core-route bills race the same
  reading (max+min=a+b) under two max/min definitions; pricing the step between the
  definitions themselves is OPEN.
- a/b vs a*(1/b) raced in Python only; Lean form via PLC.Div sameRatio not billed. OPEN.
- Fuzz grammar bounded: poly deg≤3, binary tuples ±12, one seed. Wider grammar (nested
  division depth, mod forms beyond Fermat) unrun.
- Fixes for B1–B11 proposed, not applied. Applying them changes stmtprice.py semantics;
  that is a restatement with these kills as its cases — parent/James call.
- Porting StmtPrice.lean into PL-LEAN: still James's resting call, untouched.

## Files

- `check_torture.py` — harness, sealed bars in header; exit 0, plants all flip.
- `StmtPriceTorture.lean` + `torture_lean_audit.txt` — price race + axiom plants.
- `torture_run.txt` — full run output.
- `shots/torture_price_race.png` — price-race bars + champion diagonal (viewed: subjects visible, AXIOM flags legible).
