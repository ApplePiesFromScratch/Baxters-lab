# Kill lines for my own review (sealed before the rechecks run), 2026-12-17
Each claim: V (alphabet it lives in), G (operation that reads it), theta (where it refuses), and what kills it.

C1 universal V,G,theta claim has no check that could fail it.
  V: the four repos' text and code at the pinned commits. G: search for any named falsifier of "every formal system is a carrier". theta: a falsifier I cannot read.
  KILLED if: framework/kernel/FALSIFIERS.md or any file names a procedure that could show some formal system is not a carrier.
C2 a crashed check is counted as a caught plant (framework check.py:11,13; rigor check.sh:16; PL-LEAN check.sh:12).
  V: exit codes of the gate commands. G: run each plant line with the gate made to crash for an unrelated reason. theta: none.
  KILLED if: any of the four lines reports MISSED/fails when the gate crashes instead of flagging.
C3 the census is 530 frames on 1..3 worlds, not 585.
  V: frames as successor-set relations on n labelled worlds. G: carrierlib/finite.py frames(n), and the kernel modal engine's own census. theta: a different stated definition of "frame".
  KILLED if: the code that the 585 sentence describes enumerates 585 objects under its own definition.
C3b 585 appears in five public files.  KILLED if: the count of files at HEAD is not 5.
C4a no theorem links the theta readings (Rd) to the Goedel Frame results.
  G: transitive constant dependencies of PLC.Godel.first/second. KILLED if: they reach PLC.Godel.Rd or lnot.
C4b the header's toll (soundness or omega-consistency) is wrong and the usual statement keeps the right one.
  G: cited textbook statements (PRESUMED). KILLED if: the header's "short form" can be read as one that drops consistency, so that naming a dropped toll is right.
C5 additive inverse holds only up to weigh, not as an exact pair equality.
  G: #eval of a + neg a, and the statement of add_neg. KILLED if: some theorem proves a + neg a = zero as pairs, or the README defines "ring laws" to exclude the inverse.
C6 crossing is close to tautological; the toll is chosen to fit.
  G: read the proof of crossing and valQ_ok. KILLED if: crossing rests on a lemma with content beyond restating its hypothesis.
C6b 1/(1/0) = 0 on the projective line and in wheels. PRESUMED (Carlstrom 2004 for wheels).
C7a PL-LEAN README:142 says "for every pattern" without "three places". KILLED if: the same paragraph scopes it to three places.
C7b stale copy: logic repo says 85 carriers/9 sections, framework 125/17. KILLED if: counts at HEAD differ from these.
C8 Fallacy 2 slide is not a fair description of mathematics.  KILLED if: documented mathematical practice shows identity read from resemblance and properties imported unchecked, by working mathematicians, at scale.
C9 communication slides: steps 4-8 describe a failure, not every exchange. KILLED if: the slide text scopes steps 4-8 as "can"/a failure mode.
H1 PL-LEAN: every hand-written PLC declaration is axiom-free (25 axiomful ones are generated injEq). KILLED if: my audit misses a planted axiom, or a non-generated PLC declaration carries one.
H2 practice runs agree with the textbook. KILLED if: an independent exact-fraction implementation disagrees, or the comparison misses a planted wrong value.
H3 Goedel I/II abstract proofs, Cantor, Lawvere correct. KILLED if: any carries an axiom or sorry, or the statements are not the standard shapes.

## Round 3 (audit for the two errors James named)
- K13: Over every partial order on 4 points that is a lattice (AND = meet, OR = join, D = {top}) and every fixed-point-free involutive NOT, if any structure passing all 15 carrierlib.finite laws is NOT isomorphic to {0,1}x{0,1} with coordinatewise tables, then "every passing 4-element V is built from the {0,1} tables" falls.
- K13 plant: run with NOT = identity forced on the product; it must fail (NOT has fixed points / laws fail).

## Round 4 (CL2 note tested in its own stipulated G: NOT v=1-v, AND=min, OR=max, theta=1, V a finite subset of [0,1])
- K14a: If some V != {0,1} among subsets of {k/12 : k=0..12} containing 0 and 1, closed under 1-v, with no v = 1-v exists, the sentence "an involutive NOT with no fixed point forces V={0,1} uniquely" fails in the note's own G.
- K14b: If every such V that passes all 15 laws is {0,1}, and every other such V fails LEM, then V={0,1} is forced only once LEM is demanded, so "LNC and LEM then follow ... not axioms" puts LEM on both sides.
- K14 plant: with 1/2 admitted the fixed-point filter must reject it.
- K15 (the note's G says AND = product/min): with AND = product, if the closure of {0, 1, x} under 1-v and product stays finite for some x in (0,1) on the 1/12 grid, then product closure does not by itself force V={0,1}.

## Round 5 (map each error as a procedure; reconfigure the dials and watch the output)
Dials on the CL2 procedure: AND/OR pair, theta (D = {v in V : v >= theta}), grid denominator n. NOT = 1-v throughout. V must be closed under AND and OR to count as a carrier.
- K16a (min/max, theta=1, n in {6,8,10,12}): only {0,1} passes all 15, every other candidate fails LEM and nothing else. KILLED if any n gives another passing V or another failing law.
- K16b (min/max, D = {v > 1/2}): every candidate V passes all 15. KILLED if any candidate fails any law. (Prediction: the uniqueness of {0,1} is an output of theta=1, not of the NOT demands.)
- K16c (Lukasiewicz AND=max(0,a+b-1), OR=min(1,a+b), theta=1): every closed candidate passes LEM and LNC, and every closed candidate other than {0,1} fails ANDidem. KILLED if a closed non-{0,1} V fails LEM or passes ANDidem.
- K16d (product AND, probabilistic-sum OR, theta=1): no closed candidate other than {0,1} on any grid. KILLED if one exists.
- K16 plant: --plant ignores theta (D={1} always); the K16b check must then fail (exit 1).
- K17 (idlint, run BEFORE this seal, so not a sealed prediction): idlint catches the literal "is dual numbers" and passes paraphrases with the same copula ("is the dual-number product", "is exactly dual-number multiplication"). Recorded as an observation, tier EMPIRICAL on 7 sentences.

## Round 6 (sympy 1.14.0 installed on James's yes; checks untested until now)
- K18a: propagation-logic `python tests/run.py` ends in its pass line with exit 0. KILLED if it fails or exits nonzero.
- K18b: propagation-logic `python library_verify.py` verdict PASS. KILLED if FAIL or any check errors.
- K18c: rigor `pl_verify/tests/run.py` ends in "BUILD PASSED". KILLED otherwise.
- K18d: framework carriers and kernel/carriersets `library_verify.py --all` PASS. KILLED otherwise.
- K18 plants: a planted wrong value in one sympy-backed check per repo (scratch copies) must flip its verdict. A crash counts as "plant vacuous", not caught (rule 3).

## Round 7 (pocket guide: one rapid check built from every lesson logged so far)
Guide questions Q1-Q8 (source, circularity, identity, context, outcome alphabet, frozen number, foreign standard, dial). Classification of each logged lesson to questions is my judgment (STIPULATED); the run can show coverage and dead questions, not misclassification.
- K19a: every logged lesson (25 audit rows, 7 fills, lessons 1-10, plus the uncovered claim found in my last reply) is caught by at least one question. KILLED if any is caught by none.
- K19b: no question is dead: each catches at least one logged lesson. KILLED if any catches none.
- K19c (mirror): none of 8 statements from my runs that already name their procedure is flagged. KILLED if any is.
- K19 plant: a guide with Q5 removed must leave the outcome-alphabet lessons uncaught (exit 1).
- Rigor on rigor: my last reply said "everything that needed sympy now runs" while framework tools/check.py had not been rerun. Paid now: check.py exit 0, "every verdict as recorded".
