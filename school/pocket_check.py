#!/usr/bin/env python3
"""Pocket check: mechanical rapid error check for Baxter's own work.

Runs the mechanically-checkable subset of POCKET_GUIDE.md on a text
artifact before delivery:
  1. sentence guard (procedure naming, sameness-without-cut, sealed-
     without-procedure, refusal-as-reading, bridge premise-use)
  2. word-cost meter (nature/property/trait/separation/boundary...)
  3. structure checks: falsifier named? tier named? cut named?
     numbers present without a procedure nearby?
Non-mechanical checks (sign derivation, carrier choice, fill naming)
are printed as questions the author must answer — the machine refuses
to pretend it checked them (THETA-human).
Usage: pocket_check.py <file> [--strict]
Exit: 0 PASS, 2 THETA (flags or missing structure), 1 usage error.
"""
import re, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

def run_guard(path):
    g = ROOT / "school/lab08/sentence_guard.py"
    r = subprocess.run([sys.executable, str(g), str(path)], capture_output=True, text=True)
    return r.stdout.strip(), r.returncode

def run_wordcost(path):
    w = ROOT / "lab/word_cost/word_cost.py"
    if not w.exists():
        return "word-cost meter not found", None
    r = subprocess.run([sys.executable, str(w), str(path)], capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()[:2000], r.returncode

def structure(text):
    checks = []
    checks.append(("falsifier named", bool(re.search(r"falsif|would flip|refuted if|fails if", text, re.I))))
    checks.append(("tier named", bool(re.search(r"FORCED|EMPIRICAL|CONDITIONAL|STIPULATED|PRESUMED|OPEN", text))))
    checks.append(("cut named", bool(re.search(r"\bcut\b|on this|in this (run|build|test)", text, re.I))))
    checks.append(("procedure named", bool(re.search(r"procedure|check|run|measured|computed|enumerat", text, re.I))))
    # numbers without nearby procedure words (crude carrier check)
    nums = len(re.findall(r"\b\d+\.\d+\b|\b\d{2,}\b", text))
    checks.append((f"numbers present ({nums})", nums > 0))
    return checks

def main():
    if len(sys.argv) < 2:
        print("usage: pocket_check.py <file> [--strict]"); return 1
    path = pathlib.Path(sys.argv[1])
    text = path.read_text(errors="replace")
    strict = "--strict" in sys.argv
    print(f"== POCKET CHECK: {path} ==")
    gout, gcode = run_guard(path)
    print(f"[guard] {gout}")
    wout, wcode = run_wordcost(path)
    print(f"[word-cost] {wout.splitlines()[0] if wout else 'no output'}")
    fails = []
    for name, ok in structure(text):
        print(f"[structure] {name}: {'OK' if ok else 'MISSING'}")
        if not ok and "numbers" not in name:
            fails.append(name)
    print("[human] sign derived? carrier right? fill named? G mine? premise or output? artifact heard/seen? — owed before CLOSED")
    # Verdicts (James, 2026-12-17): pass/fail is binary reification.
    # CLOSED: mechanical checks pass AND human checks answered (--human-done).
    # PARTIAL CLOSURE: mechanical pass, human checks still owed; or some
    #   mechanical checks pass with named gaps.
    # UNDESIGNATED: the artifact cannot be designated at all — missing
    #   falsifier/tier/cut/procedure means there is no reading to close.
    human_done = "--human-done" in sys.argv
    guard_ok = "PASS" in gout
    if fails:
        print(f"VERDICT: UNDESIGNATED (no reading to close; missing={fails})")
        return 3
    if not guard_ok:
        print("VERDICT: PARTIAL CLOSURE (structure present; guard flags open — restate flagged sentences)")
        return 2
    if human_done:
        print("VERDICT: CLOSED (mechanical pass; human checks answered by author)")
        return 0
    print("VERDICT: PARTIAL CLOSURE (mechanical pass; human checks owed — rerun with --human-done after answering)")
    return 2

if __name__ == "__main__":
    sys.exit(main())
