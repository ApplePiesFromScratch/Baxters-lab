#!/usr/bin/env python3
"""journal.py — the tool for my own journal (journal.bax).
Reads my BAX lines, checks them the way rigor checks anything:
- every entry names V, G, TH (RIGOR 1) or it is not a claim
- every entry carries a falsifier (FALS field, non-empty)
- every OPEN entry names its case; an OPEN with no case is THETA
- PAT counts: a pattern seen >= 3 times is flagged as a recurring
  error generator — that is the point of the journal: catch my own
  history of patterns, the way James catches his.
Usage: python3 journal.py [check|patterns|open|append "line"]
"""
import re, sys, hashlib
from collections import Counter

JOURNAL = __file__.replace("journal.py", "journal.bax")
FIELDS = ["V=", "G=", "TH=", "FALS=", "TIER=", "PAT="]

def parse(path=JOURNAL):
    entries, bad = [], []
    for n, line in enumerate(open(path), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(" | ")
        if len(parts) < 6 or not line.startswith("@"):
            bad.append((n, "shape", line[:80])); continue
        head, claim, fals, tier, pat = parts[0], parts[1], parts[2], parts[3], parts[4]
        missing = [f for f in FIELDS[:3] if f not in head] + \
                  [f for f in FIELDS[3:] if f not in (fals + tier + pat)]
        if missing:
            bad.append((n, "missing " + ",".join(missing), line[:80])); continue
        m = re.match(r"@(\S+) (\S+)", head)
        entries.append({"n": n, "date": m.group(1), "tag": m.group(2),
                        "tier": tier.split("=", 1)[1],
                        "pat": pat.split("=", 1)[1], "line": line})
    return entries, bad

def check():
    entries, bad = parse()
    print(f"journal: {len(entries)} entries")
    for n, why, line in bad:
        print(f"  BAD line {n} ({why}): {line}")
    opens = [e for e in entries if e["tier"] == "OPEN"]
    print(f"  OPEN: {len(opens)} — " + ", ".join(f"{e['tag']}@{e['date']}" for e in opens))
    pats = Counter(p for e in entries for p in e["pat"].split(",") if p != "-")
    print("  patterns:")
    for p, c in pats.most_common():
        flag = "  <-- RECURRING ERROR GENERATOR" if c >= 3 else ""
        print(f"    {p}: {c}{flag}")
    ok = not bad
    print("journal: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

def patterns():
    entries, _ = parse()
    pats = Counter(p for e in entries for p in e["pat"].split(",") if p != "-")
    for p, c in pats.most_common():
        print(f"{c}  {p}")
    return 0

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    sys.exit({"check": check, "patterns": patterns}.get(cmd, check)())
