# StmtPrice top-to-bottom rigor re-check — 2026-12-14

James's instruction: "check with the rigor top to bottom again."

- **V** = recorded verdicts and bills: `stmtprice/lean_audit.txt` (4 bills),
  `stmtprice/torture_lean_audit.txt` (14 bills), check headers and recorded
  verdicts in `stmtprice/TORTURE.md`, `stmtprice_v2/README.md`,
  `stmtprice_v2/realpairs/README.md`, and the new anchor
  `stmtprice_v2/lean/v2_lean_audit.txt` (35 bills, written this run after the
  first clean compile of the Lean draft).
- **G** = every Python check re-run from lab root AND from `/tmp` (cwd must
  not move a verdict); fresh `lean` compiles against PL-LEAN oleans
  (Lean 4.36.0, toolchain `leanprover/lean4:v4.36.0`); field-wise bill
  comparison anchored to the fresh compile, with a non-vacuity bar (parsed
  bill count must equal the BILL-line count on both sides). Harness:
  `stmtprice_v2/recheck.py`, run output in `stmtprice_v2/recheck_run.txt`.
- **θ** = RIGOR 5: a verdict or bill that moves, in either direction, FAILS
  the recheck and is reported as a finding. Nothing smoothed.

## Verdicts vs recorded verdicts (RIGOR 5)

Every recorded verdict reproduced. No bill moved. Recheck harness PASS from
lab root and from `/tmp` (rc=0 both).

| Bar | Check | Recorded | Fresh (lab / /tmp) |
|---|---|---|---|
| R1 | v1 `check_stmtprice.py` | PASS 9/9 | PASS 9/9, rc=0 / rc=0 |
| R2 | torture `check_torture.py` | harness PASS | harness PASS, rc=0 / rc=0 |
| R3 | v2 `check_stmtprice2.py` | 15/15 PASS | 15 PASS-lines + VERDICT PASS / same |
| R4 | realpairs `run_realpairs.py` | ALL PASS (6 pairs) | ALL PASS / ALL PASS |
| R5 | fresh `StmtPrice.lean` | 4 bills in `lean_audit.txt` | compiles clean; bills field-equal 4/4 |
| R6 | fresh `StmtPriceTorture.lean` | 14 bills in `torture_lean_audit.txt` | compiles clean; bills field-equal 14/14 |
| R7 | fresh `lean/StmtPriceV2.lean` | 35 bills in `v2_lean_audit.txt` | compiles clean (no error, no sorryAx); bills field-equal 35/35 |
| R7b | second fresh compile of StmtPriceV2.lean | — | agrees field-for-field with first |
| R8 | PL-LEAN untouched | clean | `git status --porcelain` empty |

Exact numbers behind the markers (fresh runs, 2026-12-14):

- **v1 (9/9):** plant `a*a=a` vs `a=a` REFUSED, witness −50 in hunt order,
  witness 2 in canonical order (check 1c); unbounded search stays THETA
  (searched 1001); finite cut pays FORCED-on-cut; in-grid split rate 2/3;
  Lean audit axiom-free, doctored audit flips check 6.
- **Torture:** F1 fuzz 238 pairs vs brute force — THETA 121 / FORCED-on-cut
  65 / REFUSED 52, **0 kills**; kills B1–B11 reproduced as KILL lines with
  PLANT-FLIPS counterparts; champions prod(x−k)=0 refused at witness n+1
  (n=1..4 shown in this capture; n=50/witness 51 in v2 C13).
- **v2 (15/15):** C9 distinct-input rate 1/2; C10 field-wise audit
  `PASS-anchored / FAIL-fields / FAIL-fields / UNANCHORED`, substring plant
  passes forgery as designed; C11 doctored axioms → `FAIL-anchor`; C12 fuzz
  238 pairs, kills=0, verdicts REFUSED 197 / THETA 41; C13 champion n=50
  REFUSED witness 51, grid 51, hunted 60; C14 hidden refusal witness 0,
  both-refuse cut FORCED-on-cut; C15 v1 still PASS 9/9.
- **Real pairs (6/6):** A doubling FORCED-on-cut rate 1 hunted 101; B1
  max+min FORCED-on-cut; B2 `max(a,0)==a` REFUSED witness −50 (grid a≥0
  rate 1); C (9,6) `x*x==9` vs `3x==9` REFUSED witness −3 (grid {0,3}
  rate 1); D `1/(1/x)==x` REFUSED witness 0; E doubling with no finite cut
  THETA. Hunt-gap plant flips C.

## Plants

| Plant | Must flip | Result |
|---|---|---|
| P1 recorded bill doctored thms 26→27 | R5 comparison FAILs | flips |
| P2 fresh axioms forged [propext]→[] | R6 anchor comparison FAILs | flips |
| P3 torture bills vs v1 audit | FAILs (name-sensitive) | flips |
| P4 `stmtprice2.parse_bills` on real #bill output | reads 0 bills (B12) | flips — see below |

## Finding B12 — parser-format kill (new, 2026-12-14)

The first run of this recheck compared bills with `stmtprice2.parse_bills`.
R5–R7 "passed" and plants P1–P3 failed to flip. Cause, verified directly:
`stmtprice2`'s `_BILL` regex expects field order
`thms= defs= quot= axioms=`; Price.lean's `#bill` emits
`axioms= ctors= types= defs= thms= recs= quot=`. The v2 parser reads **zero**
bills from real compiler output, so `{} == {}` passed vacuously.

- V = texts claiming to be #bill output. G = `parse_bills`/`audit_ok2` as
  written in stmtprice2.py. θ = field-wise match anchored to a fresh
  recompile.
- What it damages: the claim that the B11 recompile anchor has been
  *exercised* on real output. v2's C10/C11 texts were hand-written in the
  parser's own field order, so parser and test agreed because both came
  from the same wrong assumption (RIGOR 8: test the artifact people get;
  RIGOR 10: agreeing outputs ≠ one method).
- What it does not damage: `audit_ok2` fails closed on real text
  (`FAIL-no-bill`), so v2's audit never issued a false PASS; C10/C11 stand
  as statements about texts in the parser's format; the torture harness's
  own parser has the correct field order plus a non-None guard, so F3/F4
  stand. v2's 15/15 recorded verdict is unchanged — its bars never fed the
  parser real output.
- Restatement (RIGOR 4): this recheck's comparison was rewritten
  order-insensitively with a non-vacuity bar; the first run's vacuous
  R5–R7 stay on record here. The fix to `stmtprice2.parse_bills` (same
  order-insensitive parse + count bar) is proposed in DRAFT.md and **not
  applied**: the artifact under recheck is not edited to pass. Plant P4
  keeps the kill live — if the parser is ever fixed, P4 flips and B12's
  case must be restated.
- Tier: EMPIRICAL (demonstrated by direct parse test + P4).

## Lean-side v2 draft (`lean/StmtPriceV2.lean`)

Compiles clean against PL-LEAN oleans from the lab, from `/tmp` and from lab
root; no `sorry`; tactics used: rw/show/exact/have/intro/cases/refine/
unfold/plring/decide (no simp/omega/aesop/linarith/norm_num/grind — A1t
clean). Sealed bars L1–L7 (file header) all hold:

- **L1 bridge axiom-free:** `maxN_eq_max` 27 thms/77 defs `[]`,
  `minN_eq_min` 27/77 `[]`; `max_add_min_via_bridge` **39/94 `[]`** vs core
  route 73/110 `[propext]`. Route: core's `Nat.succ_max_succ` /
  `Nat.succ_min_succ` bill `[propext]`; the draft proves the succ-succ
  steps from `Nat.max_def`/`Nat.min_def` + `by_cases` +
  `Nat.succ_le_succ`/`Nat.le_of_succ_le_succ` (25/70 `[]` each), so the
  bridge never touches the propext-carrying lemmas. The torture OPEN
  (maxN = Nat.max bridge) is **closed**.
- **L2 funext plant bills:** `maxN_eq_max_funext` 29/79 quot=3
  `[Quot.sound]` — the pointwise-to-function step is priced, not free.
- **L3 refusal-aware division:** `s1c` 26/91, `s2c` 18/68, `equiv_cond`
  74/229 (equivalence of `(a/b)*b=a` valQ form and nd form, conditional on
  `¬(env 1).still`); unconditional: `s2u` 18/66, `not_s1u` 14/96,
  `not_equiv_uncond` 32/121 (witness at b=0, by `decide`). All `[]`.
  Reading: the equivalence price (74) is mostly `GD.valQ_ok`'s closure —
  the answered-value characterisation is the expensive step; refusing the
  unconditional equivalence costs 32.
- **L4 end-only plant:** `endOnly_agrees_on_ok` 72/224,
  `endOnly_hidden_answers` 13/88, `not_endonly_eq_valQ` 19/104 — a checker
  that still-checks only the final denominator agrees wherever valQ
  answers, answers on `hidden` where valQ refuses, and is therefore not
  valQ. All `[]`.
- **L5 x5 pair (PLC.Learn):** `s_fwd5` 81/205, `s_back5` 87/215,
  `equiv_fwd_back5` 88/215; anchors at `G.at4` 85/210 and 91/220 (rate
  1280 = 5·4⁴, derived). Contrast: James's `PLC.G.x5_rate_forward` bills
  8/79 — `decide` at one environment; the general statement costs 81.
  `fwd_x2_r` alone bills 63/200: the Ring/plring machinery is a fixed
  entry fee, marginal steps are cheap (x2→x5 adds 17 thms).
- **L6 rate pair (PLC.Div):** `s_rate` 79/223, `s_back` 95/261,
  `equiv_rate_back` 96/261 (rate form vs backward form of `x/(x+1)`,
  conditional on `¬(env 0 + 1).still`); unconditional both refused at
  x=−1 (`not_s_rate_uncond` 16/109, `not_s_back_uncond` 16/113) and
  `equiv_uncond_vacuous` 19/121 — the unconditional equivalence is true
  because both sides are false: equivalence ≠ truth, priced. Contrast:
  `GD.example_rate` bills 8/102 (decide at env 2); `GD.backQ_rateQ` bills
  87/255 — the equivalence (96) stands almost entirely on it plus
  `s_rate`'s direct computation.
- **L7 reproduction:** copied `maxN_add_minN` bills 10/34 quot=0 `[]` —
  exact reproduction of the torture bill in the new file.

Chart: `shots/lean_v2_bills.png` (viewed; subjects visible).

## Screenshots viewed

All four prior artifacts viewed 2026-12-14; subjects visible in each:
`stmtprice/shots/stmtprice.png` (plant table, witness 2 boxed, 26/88),
`stmtprice/shots/torture_price_race.png` (price race + champions to 51),
`stmtprice_v2/shots/stmtprice_v2.png` (B1–B11 kill→case matrix — predates
B12; the chart's claim is unchanged, B12 is a thirteenth case found after
it), `stmtprice_v2/realpairs/shots/realpairs_C.png` ((9,6) pair, witness
−3). New chart `shots/lean_v2_bills.png` viewed.

## Tiers

- Lean draft theorems: **FORCED-on-cut** (kernel-checked; bills reproduced
  on two fresh compiles and against the recorded anchor; L7 reproduces a
  torture bill exactly).
- Python mirror verdicts (v1 9/9, torture, v2 15/15, real pairs 6/6):
  **EMPIRICAL** — re-run fresh from two cwds, plants flip, fuzz vs brute
  force 0 kills on 238 pairs.
- B12: **EMPIRICAL** (direct demonstration).
- Recheck itself: **EMPIRICAL** — its first run was vacuous on R5–R7 and
  the plants caught it; the restated run is non-vacuous by construction
  (count bar) and by plant.

## Not run / still OPEN

- Wider fuzz grammar (torture OPEN, untouched).
- Lean `a/b` vs `a*(1/b)` price race via `GD.sameRatio` (torture OPEN;
  `equiv_cond` covers `(a/b)*b=a`, not this pair).
- A Lean-side pricing engine: the draft proves equivalences and refusals;
  it does not mirror `price_pair2`'s tier logic in Lean. Porting to
  PL-LEAN ports theorems, not the engine.
- `stmtprice2.parse_bills` B12 fix: proposed, not applied (James's call).
- PL-LEAN port: not attempted (James's call; see DRAFT.md).
- Framework/PL-LEAN full suites: not re-run; R8 only confirms PL-LEAN's
  tree is clean. PL-LEAN oleans used as-is.

## v2.2 restatement (2026-12-15, Claude-review case)

Claude's review of the PL-LEAN port (REPORT_FOR_BAXTER, sha256
4b610c60…) found the mirror scored both-refuse as agreement
(stmtprice2.py line 70). Reproduced in strongest form: two
refuse-everywhere functions scored rate 1/1, FORCED-on-cut — junk
equality paying FORCED, the unicorn in my own instrument.
Restated: both-refuse is no-reading (neither side produced a
reading; nothing to compare). Rate is over reading points;
noread_n reported; refuse-everywhere tiers THETA-no-readings;
FORCED-on-cut no longer pays over no-reading points. C14 restated
with case (h1/h2 cut: FORCED -> THETA-grid-agreement-only,
noread=1); C18/C19 added. check_stmtprice2 19/19 PASS.
Prior verdicts affected: any FORCED-on-cut whose cut contained
both-refuse points (C14's r2). Realpairs verdicts unchanged
(witness-based REFUSED stand; doubling/max-min FORCED cuts contain
no refusals).
