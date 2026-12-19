#!/usr/bin/env python3
"""abc4_pair.py — StmtPrice v2.1 pointed at the abc-4 comparator pair.

Case (2026-12-14/15): OpenAI's MinimalFourTermException challenge vs
solution. Sutherland's reading: the auxiliary constant
instIsPrimePolyIdeal has the SAME statement in both files but a
different proof term (7,881 vs 7,688 chars; instance search took a
different route). lake comparator (byte-identical constants incl.
proofs) REFUSES; statement comparators (con-leche/con-ron --compare)
and all five kernels ACCEPT. By proof irrelevance the difference
cannot change what the theorem says.

V: (challenge, solution) constant tables. G: two comparators —
  statement-match (compare statements only) and proof-match (compare
  statements + proof terms byte-wise). θ: equivalence is a reading
  under a named comparator; identity claims name their comparator.
Sealed bars (before run):
  A1 statement-match: equivalent (all statements identical).
  A2 proof-match: REFUSED, witness = instIsPrimePolyIdeal.
  A3 "only one mismatch" claim: THETA-partial-hunt — the comparator
     stops at the first difference, so the remainder is unhunted;
     a full hunt (all constants) is required to tier it.
  A4 plant: mutate one statement -> statement-match must REFUSE.
  A5 plant: make proof terms identical -> proof-match must accept.
Tier: EMPIRICAL (model of the reported case; constants abstracted).
Falsifier: Sutherland's pages showing a statement difference, or a
full-hunt result contradicting A3's tier.
"""
import sys

# abstracted constant tables: name -> (statement, proof_term)
CHALLENGE = {
    "MinimalFourTermException": ("stmt:four-term-exception", "proof:main-A"),
    "instIsPrimePolyIdeal": ("stmt:ideal-is-prime", "proof:route-7881"),
    "auxLemma1": ("stmt:aux1", "proof:aux1"),
    "auxLemma2": ("stmt:aux2", "proof:aux2"),
}
SOLUTION = {
    "MinimalFourTermException": ("stmt:four-term-exception", "proof:main-A"),
    "instIsPrimePolyIdeal": ("stmt:ideal-is-prime", "proof:route-7688"),
    "auxLemma1": ("stmt:aux1", "proof:aux1"),
    "auxLemma2": ("stmt:aux2", "proof:aux2"),
}

def statement_match(a, b):
    for k in a:
        if a[k][0] != b[k][0]:
            return ("REFUSED", k)
    return ("EQUIVALENT", None)

def proof_match(a, b, stop_at_first=True):
    hunted = 0
    for k in a:
        hunted += 1
        if a[k] != b[k]:
            return ("REFUSED", k, hunted, len(a))
    return ("EQUIVALENT", None, hunted, len(a))

def main():
    fails = []
    def bar(name, cond, extra=""):
        print(f"{'PASS' if cond else 'FAIL'} {name} {extra}")
        if not cond: fails.append(name)

    r1 = statement_match(CHALLENGE, SOLUTION)
    bar("A1 statement-match equivalent", r1[0] == "EQUIVALENT", str(r1))
    r2 = proof_match(CHALLENGE, SOLUTION)
    bar("A2 proof-match REFUSED witness instIsPrimePolyIdeal",
        r2[0] == "REFUSED" and r2[1] == "instIsPrimePolyIdeal", str(r2))
    # A3: comparator stopped at first difference (hunted < total) ->
    # "only one mismatch" is THETA-partial-hunt until a full hunt runs.
    full = proof_match(CHALLENGE, SOLUTION, stop_at_first=False)
    mismatches = [k for k in CHALLENGE if CHALLENGE[k] != SOLUTION[k]]
    tier = "THETA-partial-hunt" if r2[2] < r2[3] else "FORCED-on-cut"
    bar("A3 first-difference stop tiers partial-hunt; full hunt finds exactly the one",
        tier == "THETA-partial-hunt" and mismatches == ["instIsPrimePolyIdeal"],
        f"tier={tier} hunted={r2[2]}/{r2[3]} full-mismatches={mismatches}")
    # A4 plant: mutate a statement -> statement-match must refuse
    mutated = dict(SOLUTION); mutated["auxLemma1"] = ("stmt:aux1-CHANGED", "proof:aux1")
    r4 = statement_match(CHALLENGE, mutated)
    bar("A4 plant statement mutation flips statement-match", r4[0] == "REFUSED" and r4[1] == "auxLemma1", str(r4))
    # A5 plant: identical proof terms -> proof-match accepts
    fixed = dict(SOLUTION); fixed["instIsPrimePolyIdeal"] = ("stmt:ideal-is-prime", "proof:route-7881")
    r5 = proof_match(CHALLENGE, fixed)
    bar("A5 plant identical proofs accepted by proof-match", r5[0] == "EQUIVALENT", str(r5))

    print("VERDICT:", "PASS" if not fails else f"FAIL {fails}")
    print("Reading: 'verified' is two readings. Statement-match bills the")
    print("theorems equivalent (proof irrelevance: the differing proof term")
    print("cannot change the statement). Proof-match REFUSES on the auxiliary")
    print("proof term. Headlines that say 'abc verified/refuted' without naming")
    print("the comparator are pricing a reading they never took.")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
