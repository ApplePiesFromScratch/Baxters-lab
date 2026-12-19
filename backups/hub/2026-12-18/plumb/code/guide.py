"""Coverage run for the pocket guide. Each logged lesson is tagged with the guide questions that catch it.
The tags are my judgment (STIPULATED). The run shows uncovered lessons, dead questions and mirror flags."""
import sys, re
Q = {"Q1": "source", "Q2": "circularity", "Q3": "identity", "Q4": "context", "Q5": "outcome alphabet",
     "Q6": "frozen number", "Q7": "foreign standard", "Q8": "dial"}
L = [  # (lesson, origin, questions)
 ("4-element V offered as a dial change", "audit", "Q2 Q8"),
 ("CL2 note called false", "audit", "Q2 Q4"),
 ("'classical logic' gives 20 tautologies", "audit", "Q2"),
 ("falsifier read as testing the word formal", "audit", "Q4"),
 ("claim 'is' the logical-matrix result", "audit", "Q3"),
 ("g 'is true in the standard model'", "audit", "Q1 Q3"),
 ("the mix 'is' dual numbers", "audit", "Q3"),
 ("back_fwd 'is' the AD agreement", "audit", "Q3"),
 ("workbook numbers 'match' Bishop", "audit", "Q1 Q3"),
 ("first/second have the HBL 'shape'", "audit", "Q3"),
 ("comm slides 'match' published effects", "audit", "Q3 Q7"),
 ("rigor method 'close to preregistration'", "audit", "Q3"),
 ("'the Lean is real and clean'", "audit", "Q1"),
 ("crossing 'close to tautological'", "audit", "Q1"),
 ("four lemmas 'are real theorems'", "audit", "Q1"),
 ("proofs 'correct', models 'good'", "audit", "Q1"),
 ("practice values 'Correct.'", "audit", "Q1"),
 ("x/x refused 'as a field requires'", "audit", "Q1 Q7"),
 ("585 'not a frame count'", "audit", "Q1 Q6"),
 ("'no check could fail' the claim", "audit", "Q1"),
 ("the toll 'is consistency'", "audit", "Q1 Q7"),
 ("finite V 'fails' for intuitionistic logic", "audit", "Q1 Q7"),
 ("Fallacy 2 'not fair' to mathematics", "audit", "Q4 Q7"),
 ("slides 'sound', fills 'mostly right'", "audit", "Q1 Q6"),
 ("pairs 'form a commutative semiring'", "audit", "Q1"),
 ("'the logic repo' = propagation-logic, unasked", "fill", "Q4"),
 ("universal claim read as empirical", "fill", "Q4"),
 ("CL2 G filled with Boolean operations", "fill", "Q2 Q4"),
 ("Godel 'short form' = textbook statement", "fill", "Q4 Q7"),
 ("comm title read as every exchange failing", "fill", "Q4"),
 ("'most fills are right'", "fill", "Q1 Q6"),
 ("Fallacy 2 scope and 'affects' as typo", "fill", "Q4"),
 ("L1 CL2 prose credits NOT; theta does it", "lesson", "Q2 Q8"),
 ("L1b insight prose treated as a paid claim", "lesson", "Q4"),
 ("L2 4-element V built from tables under test", "lesson", "Q2"),
 ("L3 crash and catch share one symbol", "lesson", "Q5"),
 ("L4 pipe hid an exit code", "lesson", "Q5"),
 ("L5 idlint PASS read as no identity", "lesson", "Q5 Q8"),
 ("L6 585 copied without its definition; my '5 files'", "lesson", "Q6"),
 ("L7 falsifier read in my alphabet", "lesson", "Q4"),
 ("L8 gate hard-codes 85 carriers in 9 sections", "lesson", "Q6"),
 ("L9 single-carrier run rewrites history; hearing passes 1 seal", "lesson", "Q5"),
 ("L9b unknown key prints PASS on 0 of 0", "lesson", "Q5"),
 ("prior art, projective 1/(1/0) as standards", "lesson", "Q7"),
 ("last reply: 'everything runs' before check.py rerun", "today", "Q1"),
 ("'25 of 29' framework checks; output not kept, run shows 28", "today", "Q6"),
]
CLEAN = ["lake build exits 0", "K13: 12 of 108 structures pass, all the product", "sweep: 31 of 31 pass under D={v>1/2}",
         "pl_verify: 233 of 233 certified match gold", "plant: dropped Leibniz term fails by name, exit 1",
         "ledger verify: chain unbroken", "check.py exit 0, every verdict as recorded", "idlint plants: 19 of 19 caught"]
drop = sys.argv[1:]  # plant: remove questions
cover = {q: 0 for q in Q if q not in drop}
uncovered = []
for name, origin, qs in L:
    hit = [q for q in qs.split() if q in cover]
    for q in hit: cover[q] += 1
    if not hit: uncovered.append(name)
print(f"lessons: {len(L)}  uncovered: {uncovered}")
print("catches per question:", {f"{q} {Q[q]}": n for q, n in cover.items()})
dead = [q for q, n in cover.items() if n == 0]
print("dead questions:", dead)
JUDGE = re.compile(r"\b(is|are|match\w*|shape|correct|real|clean|close to|fails?|sound|mostly|good|true|form)\b", re.I)
RUN = re.compile(r"\b(exit|exits|run|verify|build|plant|of \d+|\d+ of)\b|[A-Z]\d+:", re.I)
def q1_flag(s): return bool(JUDGE.search(s)) and not RUN.search(s)
flagged = [s for s in CLEAN if q1_flag(s)]
audit = [n for n, o, q in L if o == "audit"]
caught = [s for s in audit if q1_flag(s)]
print(f"mechanical Q1 proxy: clean flagged {len(flagged)} of {len(CLEAN)} {flagged}; audit rows flagged {len(caught)} of {len(audit)}")
print("audit rows the proxy misses:", [s for s in audit if not q1_flag(s)])
sys.exit(1 if uncovered or dead else 0)
