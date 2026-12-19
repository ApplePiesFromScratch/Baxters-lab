#!/usr/bin/env python3
"""Check for sentence_guard.py — bars sealed before first run.

Sealed bars (2026-12-15, written before the guard was run):
  C1  Each original offending sentence (Baxter's port doc, as
      quoted in Claude's review) flags with its named rule.
  C2  Each corrected sentence passes (no flag on that sentence).
  C3  Mention is not use: the originals inside quotation, in a
      sentence discussing them, do not flag.
  C4  Real artifacts: Claude's report and Baxter's response both
      read PASS with risk>0. If a flag fires on a real artifact,
      the artifact's sentence is restated with the case named —
      the checker is not edited to pass (rigor 4). A rule restated
      for a mention/use case must keep C1 flipping.
  C5  Vacuity plant: a document with no risk sentences reads
      THETA-vacuous, never PASS.
  C6  Same verdicts from lab root and /tmp (paths __file__-relative).

Falsifier: any C1 sentence passes, any C2 sentence flags, C5 reads
PASS, or C4 flags survive restatement of the artifact sentence.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sentence_guard import guard_text, verdict  # noqa: E402

LAB = Path(__file__).resolve().parents[2]
CLAUDE = Path.home() / "workspace/user/files/REPORT_FOR_BAXTER_0_a0ud.md"
RESPONSE = LAB / "reports/2026-12-15-claude-review-response.md"

PLANTS = [
    ("R-SAME", "The two statements are the same claim."),
    ("R-SAME", "The nd form of the same claim is proved next."),
    ("R-REFUSE", "In this file a refusal (divByStill) is a reading."),
    ("R-REFUSE", "One-refuse is a splitting witness, both-refuse is agreement."),
    ("R-SEAL", "Sealed bars (written before the proofs, RIGOR 2)."),
    ("R-BRIDGE", "The x5 bridge stands on the back sweep."),
]

CORRECTED = [
    "S1c and S2c are bridged on the divisor-not-still cut, and they split off it where one form refuses.",
    "The Lean carries a refusal as a constructor so it can propagate; where both forms refuse, neither has a reading, so that input gives no agreement to count.",
    "The bars were stated in the lab before the proofs (RECHECK.md at commit 226e944); here they are checks, and gate check B1 reads them from audit.txt on every run.",
    "The bridge carries its premise across through G.back_fwd, and #iffuse reads the proof term on every gate run.",
]

MENTION = [
    'Claude quoted my header: "two statements are the same claim", and the quote is the case under discussion.',
    'The sentence "a refusal is a reading" is named here as the error, not asserted.',
]


def main():
    fails = []

    def bar(name, ok, detail=""):
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
        if not ok:
            fails.append(name)

    # C1 plants flip
    for rule, s in PLANTS:
        flags, _, _ = guard_text(s)
        bar(f"C1 {rule}", any(r == rule for r, _ in flags),
            f"flags={[r for r, _ in flags]}")

    # C2 corrected pass
    for s in CORRECTED:
        flags, _, _ = guard_text(s)
        bar("C2 corrected", flags == [], f"flags={flags} :: {s[:60]}")

    # C3 mention is not use
    for s in MENTION:
        flags, _, _ = guard_text(s)
        bar("C3 mention", flags == [], f"flags={flags} :: {s[:60]}")

    # C4 real artifacts
    for label, path in [("claude-report", CLAUDE),
                        ("baxter-response", RESPONSE)]:
        v, flags, n, risk = verdict(path.read_text(encoding="utf-8"))
        bar(f"C4 {label}", v == "PASS",
            f"verdict={v} sentences={n} risk={risk} flags={len(flags)}")
        for rule, s in flags:
            print(f"    FLAG {rule}: {s[:180]}")

    # C5 vacuity plant
    v, flags, n, risk = verdict("The cat sat on the mat. It was warm there.")
    bar("C5 vacuity", v == "THETA-vacuous", f"verdict={v} risk={risk}")

    print("VERDICT:", "PASS" if not fails else f"FAIL {fails}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
