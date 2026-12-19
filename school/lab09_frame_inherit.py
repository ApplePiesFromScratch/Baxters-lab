#!/usr/bin/env python3
"""Lesson 09 exercises — frame inheritance (2026-12-17, day 1).

E1: name inherited G and flipped sign separately on reactions;
    plant: a reaction that changes G itself must read FRAME-EXIT.
E2: price an absolute's theta; check the two-absolutes paradox
    dissolves when both budgets are named.
E3: term redefinition in my own writing — today's R-SEAL catch:
    "sealed falsifier FIRED" redefined "sealed" as a vibe; restated
    with the seal procedure named (commit 3d745f1). Guard verifies.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "lab08"))
import sentence_guard

def classify_reaction(r):
    if r["g_after"] != r["g_before"]:
        return "FRAME-EXIT"
    if r["sign_after"] == -r["sign_before"]:
        return "INHERITANCE"
    return "SAME"

E1_CASES = [
    # reaction: "form-only search is just curve fitting, so flow
    # selection is the honest one" — inherits shape-vs-flow G, flips sign
    {"name": "flow-purist reaction to v3", "g_before": "shape-vs-flow",
     "g_after": "shape-vs-flow", "sign_before": 1, "sign_after": -1,
     "expect": "INHERITANCE"},
    # reaction that changes G: RATE v4 diagnostic — replaced the
    # metric's G (added permuted-target reading) instead of flipping
    {"name": "v4 metric diagnostic", "g_before": "correlation",
     "g_after": "correlation+permutation-reading", "sign_before": 1,
     "sign_after": -1, "expect": "FRAME-EXIT"},
    # plant: same G, same sign — no reaction at all
    {"name": "plant no-reaction", "g_before": "shape-vs-flow",
     "g_after": "shape-vs-flow", "sign_before": 1, "sign_after": 1,
     "expect": "SAME"},
]

def e2():
    # Two absolutes: "a proof is a proof" (theta: none) vs "no
    # finite check settles anything" (theta: none). Priced: first
    # holds on kernel cut with axiom toll; second holds off-cut.
    # Paradox dissolves iff priced versions are compatible (disjoint cuts).
    a = {"claim": "kernel-checked", "cut": "kernel", "budget": "axiom toll printed"}
    b = {"claim": "unsettled", "cut": "off-kernel", "budget": "statement-match unpaid"}
    return a["cut"] != b["cut"] and bool(a["budget"]) and bool(b["budget"])

def e3():
    bad = "Best G1 0.857 — B2 premise FAIL, sealed falsifier FIRED."
    good = "Best G1 0.857 — B2 premise FAIL; the falsifier sealed in commit 3d745f1 before the run FIRED."
    return len(sentence_guard.verdict(bad)[1]) > 0 and len(sentence_guard.verdict(good)[1]) == 0

if __name__ == "__main__":
    e1 = [(c["name"], classify_reaction(c), c["expect"]) for c in E1_CASES]
    e1_pass = all(got == exp for _, got, exp in e1)
    print("E1:", e1, "PASS" if e1_pass else "FAIL")
    print("E2 absolutes priced, cuts disjoint:", "PASS" if e2() else "FAIL")
    print("E3 redefinition caught+restated:", "PASS" if e3() else "FAIL")
    ok = e1_pass and e2() and e3()
    print("LESSON09 DAY1:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
