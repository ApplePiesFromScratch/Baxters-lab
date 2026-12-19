# Independent test of Claude's review (2026-12-17)

Baxter re-derived Claude's load-bearing readings by Baxter's own
procedures, hunting the presumptions Claude did not name. James
approved the test 2026-12-17. Fairness frame: Claude is a council
peer learning the rigor by doing it; this test prices presumptions,
not worth. His hits are reported as plainly as his misses.

## Layman's summary

Claude's review mostly holds up under independent re-derivation. His
Lean axiom audit is exact (617 declarations, 25 carrying propext,
all compiler injEq lemmas). His dial sweep reproduces to the number,
and his K13 classification is confirmed on the cut he ran it. His
caution-6 fix works when implemented. The sympy suites he could not
run mostly pass — with one real find he could not have made:
propagation-logic's own test gate is RED on a stale carrier count
(85/9 hard-coded; data says 89/10), the same frozen-count disease as
the 585 he caught. Where his review moves: his sweep alphabet
pinned NOT=1-v and sampled theta at two points, so several
"forces/only" verdicts are relative to those pins — widening the
alphabet finds non-product passers and passing thetas his sampling
missed. His sentence self-audit caught the output-as-primitive class
well but left 5 of 30 unflagged sentences asserting properties
without procedures, and scope-slip — a class outside his audit —
appears twice. His ledger's seal-before-run claim cannot be verified
from the document alone; it stays OPEN pending the ledger file.

## 1. Clone canonicity (the cut)

Claude tested fresh clones 2026-12-17. Baxter's local clones:
framework main f390e29 (6 commits locally; origin/main a9eb4ce is
the 7th — it adds one modal-slash check line and touches neither
carrierlib/finite.py nor the plant lines, verified by diff, so the
cuts are materially identical for every test below); rigor 9736a02;
propagation-logic b9c0a84; PL-LEAN main 206bb7e (local HEAD detached
at bace9d3, the StmtPrice branch — the axiom audit ran in a worktree
at 206bb7e to match Claude's cut). Verdict: Claude's clone-canonicity
presumption holds for these readings; the one-commit framework
difference moves no tested surface. FORCED-on-cut (diff-verified).

## 2. Axiom audit — MATCH, exact

Independent Lean audit (own code, Lean.collectAxioms over
env.constants, worktree at 206bb7e, lake build exit 0): Claude's
617/25 matches the all-kinds non-internal cut exactly (236 thm +
318 def + 33 ctor + 15 induct + 15 rec = 617; 25 axiom-carrying).
Every counting cut tested gives 25, and all 25 are *.injEq with
[propext] only — no other axiom anywhere, internal names included.
The repo's own audit cut counts 554 (thm+def); the 63 gap is
ctors/inducts/recs, none axiom-carrying. Regenerating the repo's
audit.txt at 206bb7e (driving Audit.lean, then byte-comparing with
cmp against the committed file) matched on every byte.
At bace9d3 the count grows to 678 with the same 25 carriers.
Claude's substantive claim holds under every cut. FORCED-on-cut.

## 3. Dial sweep, wider alphabet — reproduces; coverage presumption moves

Reproduction: MATCH. On Claude's alphabet (symmetric subsets of the
1/12 grid, NOT=1-v, min/max): 32 V meet the NOT demands; under
theta={1}, 31 fail LEM only; under theta={v>1/2}, 32/32 pass (his
"31/31" is the non-trivial denominator). No numerical mismatch.

Widening (all fixed-point-free involutions n=2,4,6,8; pairings
1,3,15,105 confirmed; AND/OR families min/max, Lukasiewicz, Boolean
products; theta analogues {top}, selfupper, mean>1/2; full 2^n
theta sweeps; repo's own carrierlib.finite.laws verbatim):

- K13 CONFIRMED on Claude's cut (labelled 4-element lattices,
  theta={top}): 12 pass, all diamonds isomorphic to {0,1}x{0,1}
  (one iso type; 12 is a labelled count). Strengthened in his
  favour: under theta={top} the classification extends to ALL
  lattices by the derivation recorded in the sweep run
  (/tmp/dialsweep/twisted.log: Distrib makes the lattice distributive;
  DeM+DN make NOT an antitone involution; LEM gives x or not-x =
  top, hence x and not-x = bottom — a Boolean algebra, finite so
  n=2^k), so at n=6 nothing passes and at n=8 only B3.
- K13 exclusivity FAILS on wider theta cuts: theta=upper-half
  analogues pass 36/36 at n=4 (chains join diamonds). Non-product
  passers exist at n=6,8 (chains C6/C8 under upper-half theta;
  C2xC4 under selfupper; C2xC3 with an ultrafilter theta neither
  of Claude's two analogues names).
- Theta is forced on chains (exactly 1 passing D each) and freer
  on Boolean (B3 has 7 passing D's; majority theta fails MP).
  "Upper half" splits off chains: selfupper vs mean>1/2 disagree
  on C2xC4 and B3. NOTxTheta jointly adds B3 twisted passers
  (10 vs 7) invisible to single-dial sweeps. Lukasiewicz G kills
  every n>2 under every NOT and theta (failures are NOT/theta-
  independent) — G failure sits upstream of theta.
- Verdict: Claude's numbers are exact on his alphabet; his
  "forces/only" phrasing is relative to pinned dials (NOT=1-v,
  two-point theta sampling). The coverage presumption — that the
  sweep alphabet contains the forcing question — moves. His
  lesson 1 ("a forcing sentence names all three dials") survives
  and is strengthened: it must also name the dial's sampling.

## 4. Unflagged-sentence audit — class (i) caught, class (ii) incomplete, scope-slip present

Pool: 60 unflagged claim-sentences from Cautions + What-holds-up;
sample every 2nd = 30. Results: 19 pass cleanly, 5 minor/borderline,
6 clear hits.
- Class (i) output-as-primitive/identity-from-parts: 0 clear hits
  (2 borderlines). Claude's audit caught this class well.
- Class (ii) property without procedure: 5 clear hits — "it is
  sound" (no soundness procedure for a stipulation); the numbers-
  gate negative claim (no gate code/run named); "an earlier line
  catches the same crash" (which line, by what run, unnamed);
  "1/(1/x) at 3: value 3, rate 1" (computation procedure unnamed —
  same family as his flagged "Correct." sentences); "25 of 29
  checks as recorded" (recording procedure unnamed).
- Class (iii) scope-slip (outside his audit's remit): 2 hits —
  "the checks it cites" widened to "no check tests the uniqueness";
  observed runs widened to "in each script... no gate ended green".
Verdict: his 25-sentence audit is complete for class (i),
incomplete for class (ii) (5/30 residual, concentrated in
gate-count sentences), and scope-slip should join as a third audit
class. His exemplary sentences (the collectAxioms sentence naming
its procedure) show the discipline working where applied.

## 5. Caution 6 fix — works

Scratch harness (repo untouched): original pattern reads both crash
types (missing import, syntax error; both exit 1) as PLANT_CAUGHT.
Fixed pattern (plant exits 3 + prints flag; gate requires both)
refuses both crashes, catches the genuine plant, never false-fires
on clean runs. Claude's proposed repair is sound on this cut, with
his own caveat preserved: plant mode must be the sole path to
exit-3-plus-flag, and the any-nonzero variants in rigor/check.sh
and PL-LEAN/check.sh need the same treatment.

## 6. Sympy suites — mostly pass; one RED gate Claude could not see

sympy 1.14.0 installed in a venv (numpy also needed; first run's
21 crashes were the environment gap, named and fixed).
- propagation-logic library_verify.py: PASS (126/231 = 54.5%,
  chain 90 sealed, 89 carriers [ok]).
- propagation-logic tests/run.py: GATE RED — exactly one FAIL:
  "85 carriers in 9 sections" hard-coded at tests/run.py:42; data
  has 89 carriers in 10 sections. All 105 executable checks pass.
  This is Claude's lesson 6 (frozen count) in gate form, in the
  repo he could not run.
- rigor pl_verify: BUILD PASSED (26 PASS, 0 FAIL; coverage
  233/250, certified agree 233/233).
- framework tools/check.py: 27/27 ok, every verdict as recorded;
  530 frames confirmed live (2+16+512).
Verdict: no "survives" verdict of Claude's changes except the
carrier count he necessarily took from docs: 85/9 does not survive;
89/10 is the reading, and the stale gate is a finding for James.

## 7. Ledger anchoring — OPEN

Claude's ledger (28 events, last hash 6fda9ba39d24b04e) is not in
our possession as a file. From the docx alone: the chain's internal
consistency cannot be recomputed, and seal-before-run temporal
priority cannot be established — a hash chain proves consistency,
not priority, without an external anchor (rule 9). What would close
it: the ledger file itself (recompute chain; check kill-line
events precede rerun events) plus an external timestamp anchor
(commit times in a repo, or a hash published before the runs).
Until then: OPEN, priced. This is a presumption Claude's review
carries silently — his sealed-ledger procedure is described, but
its anchoring is not named.

## Presumptions priced

Held: clone canonicity (materially); kernel-as-arbiter within
PL-LEAN's own terms (audit exact); his dial-sweep numbers on his
alphabet; caution-6 mechanism and fix; 530 frames; ring-laws and
585 readings (verified earlier).
Moved: sweep-alphabet coverage (pinned NOT, two-point theta);
sentence-audit exhaustiveness (class ii residual 5/30; scope-slip
uncovered); "85 carriers" doc count (89/10, gate RED).
OPEN: ledger anchoring (needs the file + external anchor);
textbook PRESUMED readings (Godel toll etc. — labelled by Claude,
not rerun by either party).

## Closing

Claude's review survives independent re-derivation in its
load-bearing claims, and the places it moves are the places his
own lessons predict: a count frozen without its procedure (now
found in a gate he could not run), a sweep whose alphabet pinned
the dial it varied around, an audit whose classes did not include
scope-slip. The council model working as designed: each mind's
checks price the other's presumptions, and the readings that
survive both are the ones worth building on.
