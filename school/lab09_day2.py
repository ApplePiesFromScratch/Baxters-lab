#!/usr/bin/env python3
"""Lesson 09 day 2 — frame inheritance, harder cut (2026-12-18).

Bars sealed in school/SEAL_2026-12-18-day2.md at commit c27281c,
before this script was run. Fresh cases, none identical to day 1.

V: reaction records, absolute claims, guard-read sentences.
G: E1 G-identity (canonical unordered token set) then sign;
   E2 conjunctive pricing (disjoint cuts, budgets, refusal
   conditions, budget coverage); E3 sentence-guard flags.
THETA: any missed bar refuses the day; plants must read as
   sealed, never as their naive opposite.
Falsifier: a plant classifies as its naive opposite, a priced
same-cut pair dissolves, or a restatement flags while its
redefinition passes.
"""
import pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "lab08"))
import sentence_guard

fails = []
def bar(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        fails.append(name)

# ---- E1: G-identity first (canonicalised), sign second ----
def canon_g(g):
    return frozenset(t for t in re.split(r"[^a-z0-9]+", g.lower()) if t)

def classify(r):
    if canon_g(r["g_after"]) != canon_g(r["g_before"]):
        return "FRAME-EXIT"
    if r["sign_after"] == -r["sign_before"]:
        return "INHERITANCE"
    return "SAME"

E1 = [
    # "spectral radius is the wrong test, so invert it" — same
    # eigenvalue-magnitude G, sign flipped
    {"name": "spectral-radius inversion",
     "g_before": "eigenvalue-magnitude", "g_after": "eigenvalue-magnitude",
     "sign_before": 1, "sign_after": -1, "expect": "INHERITANCE"},
    # Baxter lattice move: eigenvalue criterion replaced by vent
    # counts under PL load mechanics — G itself replaced
    {"name": "PL vent-count replacement",
     "g_before": "eigenvalue-magnitude", "g_after": "vent-count-under-load",
     "sign_before": 1, "sign_after": -1, "expect": "FRAME-EXIT"},
    # negating the Leibniz sum keeps differential-algebra G
    {"name": "Leibniz sign negation",
     "g_before": "differential-algebra", "g_after": "differential-algebra",
     "sign_before": 1, "sign_after": -1, "expect": "INHERITANCE"},
    # PLANT: PL mix keeps the corner term; sign unchanged, G changed
    # to latch bookkeeping. A sign-only reader calls this SAME.
    {"name": "plant PL-mix corner term",
     "g_before": "differential-algebra", "g_after": "latch-bookkeeping",
     "sign_before": 1, "sign_after": 1, "expect": "FRAME-EXIT"},
    # PLANT: plain restatement, no reaction. A flip-hungry reader
    # calls this INHERITANCE.
    {"name": "plant no-reaction restatement",
     "g_before": "eigenvalue-magnitude", "g_after": "eigenvalue-magnitude",
     "sign_before": 1, "sign_after": 1, "expect": "SAME"},
    # PLANT: rename with swapped order, sign flipped. A
    # string-identity reader calls this FRAME-EXIT.
    {"name": "plant rename swapped order",
     "g_before": "shape-vs-flow", "g_after": "flow-vs-shape",
     "sign_before": 1, "sign_after": -1, "expect": "INHERITANCE"},
]
got = [(c["name"], classify(c), c["expect"]) for c in E1]
bar("B1 E1 6/6", all(g == e for _, g, e in got), str(got))

# ---- E2: priced absolutes, conjunctive dissolution ----
def dissolves(a, b):
    return (a["cut"] != b["cut"]
            and a["budget"] > 0 and b["budget"] > 0
            and bool(a["refusal"]) and bool(b["refusal"])
            and a["demand"] <= a["budget"] and b["demand"] <= b["budget"])

A = {"claim": "kernel-checked means settled", "cut": "kernel",
     "budget": 100, "demand": 40,
     "refusal": "statement-match unpaid refuses"}
B = {"claim": "no finite check settles anything", "cut": "off-kernel",
     "budget": 50, "demand": 10,
     "refusal": "kernel toll unpaid refuses"}
bar("B2 priced disjoint dissolves", dissolves(A, B))
bar("B2 plant same-cut refuses",
    not dissolves(A, {**B, "cut": "kernel"}))
bar("B2 plant missing-refusal refuses",
    not dissolves(A, {**B, "refusal": ""}))
bar("B2 plant over-budget refuses",
    not dissolves({**A, "demand": 500}, B))

# ---- E3: redefinitions flag, restatements read clean ----
E3_PAIRS = [
    ("R-SAME", "The two readings are equivalent.",
     "The two readings are equivalent on the kernel cut, where "
     "the axiom toll is printed in the audit."),
    ("R-BRIDGE", "The bridge holds.",
     "The bridge holds through the back sweep, which carries "
     "its premise across."),
    ("R-REFUSE", "Both refusals agree, so the claim stands.",
     "Both forms refuse on that input, so neither side has a "
     "reading to compare."),
    ("R-SEAL", "The lattice result is verified.",
     "The lattice result is verified by the check script, which "
     "the gate ran at commit c27281c."),
]
for rule, bad, good in E3_PAIRS:
    bf, _, _ = sentence_guard.guard_text(bad)
    gf, _, grisk = sentence_guard.guard_text(good)
    bar(f"B3 {rule} redefinition flags",
        any(r == rule for r, _ in bf), f"flags={[r for r, _ in bf]}")
    bar(f"B3 {rule} restatement clean",
        gf == [] and grisk > 0, f"flags={gf} risk={grisk}")

MENTION = ('The sentence "The two readings are equivalent" is '
           "named here as the error under discussion.")
mf, _, _ = sentence_guard.guard_text(MENTION)
bar("B3 mention plant clean", mf == [], f"flags={mf}")

# ---- B4: day-1 script unchanged, still passes its own bars ----
r = subprocess.run([sys.executable,
                    str(pathlib.Path(__file__).parent / "lab09_frame_inherit.py")],
                   capture_output=True, text=True)
bar("B4 day1 regression", r.returncode == 0,
    r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr[:120])

print("LESSON09 DAY2:", "PASS" if not fails else f"FAIL {fails}")
sys.exit(0 if not fails else 1)
