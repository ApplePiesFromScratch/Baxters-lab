#!/usr/bin/env python3
"""Sentence-procedure guard — lesson 08 instrument (2026-12-15).

Frame (named before build, per rigor):
  V = sentences of a markdown report, after mention-stripping
      (quoted prose and fenced code are mentions, not uses;
      inline-code identifiers are kept as procedure names).
  G = four risk rules, each reading one OUTPUT-AS-WORLD shape:
      R-SAME    sameness/equivalence asserted without a cut named
      R-SEAL    sealed/verified/pass asserted without a procedure
                named in the sentence or the next one
      R-REFUSE  a refusal asserted as a reading, or two refusals
                asserted as agreement/equality
      R-BRIDGE  a bridge/link asserted without a premise-use
                procedure named in the sentence or the next one
  THETA = a sentence is REFUSED (flagged) when a rule fires.
      A document with zero risk sentences read is THETA-vacuous,
      never PASS: fails-closed is not ran (B12 lesson).

Scope honesty: this guard reads prose shape only. It cannot decide
whether a proof term uses its premise (#iffuse does that in Lean)
or whether a named procedure actually ran (the gate does that).
It refuses sentences whose reading no named procedure produces.

Falsifier: an original offending sentence from the Claude review
passes unflagged, or a corrected sentence flags. Plants in
check_sentence_guard.py carry both directions.
Tier: EMPIRICAL (patterns from five real cases, not a grammar).
"""
import re
import sys
from pathlib import Path

SAME_PAT = re.compile(
    r"\b(same claim|same statement|are equivalent|is equivalent|"
    r"equivalent to|identical|one claim|same reading)\b", re.I)
CUT_MARK = re.compile(
    r"\b(bridged|cut|where|provided|holds on|split|off it|"
    r"without|under)\b", re.I)

# Restatements after first run (2026-12-15), each with its case;
# C1 plants must still flip (rigor 11):
#  - SEAL_PAT case-insensitive: capital "Sealed" at sentence start
#    was missed (C1 plant).
#  - REFUSE_PAT copula-assertion only + reportative exclusion:
#    Claude's headings report the fault ("was read as", "Counting
#    ... then follows") — report is mention, not use. Parenthetical
#    allowed: "a refusal (divByStill) is a reading" (C1 plant).
#  - Marker window prev+same+next: procedure named one sentence
#    earlier is named (Claude on equiv_cond; Baxter Q1 on #iffuse).
#  - Fenced code is procedure evidence in the window: "each proved
#    as" + the proof term shown is the procedure (Claude finding 1).
#  - PREMISE_MARK adds split|pairing: a bridge can be read by its
#    split witness off the cut, a second route (Claude finding 3).
#  - Bare "pass" removed, PASS kept case-sensitive: "so it can
#    pass through later steps" is ordinary English, not a verdict
#    claim (Claude finding 2, false positive from the case fix).
#  - Window widened to +-2 sentences: "#iffuse in Price.lean
#    prints..." names the procedure two sentences before "passes"
#    (Claude finding 1, Its limit). Discourse distance 2 is local;
#    single-sentence plants still flip.
SEAL_PAT = re.compile(
    r"\b(sealed|verified|proven|proved|passes|passed)\b|(?-i:\bPASS\b)",
    re.I)
#  - PROC_MARK plural forms: "passes my checks" names its procedure
#    (LESSON_08 falsifier line); \bcheck\b missed "checks".
PROC_MARK = re.compile(
    r"\b(check|checks|gate|gates|audit|ledger|hash|sha256|ran|run|reproduced|"
    r"read from|commit|tool|script|printed|re-ran|lines? \d|"
    r"verified by|iffuse|sentinel|codeblockevidence)\b", re.I)

REFUSE_PAT = re.compile(
    r"(refusals?\s*(\([^)]*\))?\s+(is|are)\s+(a\s+)?reading|"
    r"both-refuse is agreement|"
    r"refusals?\s+(agree|are equal|is agreement)|"
    r"two refusals\s+(agree|are equal|is agreement)|"
    r"refuse[^.]{0,30}counts as agreement)", re.I)
#  - REPORTATIVE adds said|says|wrote: "my exploration said a
#    refusal is a reading" reports the fault by attribution; the
#    claim is about the text, not about theta (FOR_CLAUDE packet,
#    dogfood run 2026-12-15). Same class as described/quoted.
REPORTATIVE = re.compile(
    r"\b(was read as|read as|then follows|counting|described|"
    r"quoted|named here|reports?|called|said|says|wrote)\b", re.I)

BRIDGE_PAT = re.compile(
    r"\b(bridge|bridges|linked|link)\b[^.]{0,60}"
    r"\b(stands on|shows|proves|links|carries|holds)\b", re.I)
PREMISE_MARK = re.compile(
    r"\b(premise|proof term|uses|use its|carries|across|"
    r"back_fwd|iffuse|through|split|pairing|codeblockevidence)\b", re.I)

RISK_PAT = re.compile(
    r"\b(same claim|equivalent|identical|sealed|verified|proved|"
    r"proven|passes|passed|PASS|refusal|refuse|bridge|linked)\b", re.I)


def strip_mentions(text):
    """Remove fenced code and quoted prose (mentions, not uses).
    Inline code keeps its text: identifiers name procedures."""
    text = re.sub(r"```.*?```", " codeblockevidence ", text, flags=re.S)
    text = re.sub(r'"[^"]{2,}"', " ", text)
    text = re.sub(r"“[^”]{2,}”", " ", text)
    text = text.replace("`", "")
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    lines = [ln for ln in text.splitlines()
             if not ln.lstrip().startswith("|")]
    return "\n".join(lines)


def sentences(text):
    flat = re.sub(r"\s+", " ", strip_mentions(text))
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9#*\-])", flat)
    return [p.strip() for p in parts if len(p.strip()) > 12]


def guard_text(text):
    """Return (flags, n_sentences, n_risk). flags: (rule, sentence)."""
    sents = sentences(text)
    flags = []
    risk = 0
    for i, s in enumerate(sents):
        lo = max(0, i - 2)
        window = " ".join(sents[lo:i + 3])
        if RISK_PAT.search(s):
            risk += 1
        if SAME_PAT.search(s) and not CUT_MARK.search(s):
            flags.append(("R-SAME", s))
        if SEAL_PAT.search(s) and not PROC_MARK.search(window):
            flags.append(("R-SEAL", s))
        if REFUSE_PAT.search(s) and not REPORTATIVE.search(s):
            flags.append(("R-REFUSE", s))
        if BRIDGE_PAT.search(s) and not PREMISE_MARK.search(window):
            flags.append(("R-BRIDGE", s))
    return flags, len(sents), risk


def verdict(text):
    flags, n, risk = guard_text(text)
    if risk == 0:
        return "THETA-vacuous", flags, n, risk
    if flags:
        return "REFUSED", flags, n, risk
    return "PASS", flags, n, risk


def main(argv):
    bad = 0
    for name in argv[1:]:
        text = Path(name).read_text(encoding="utf-8")
        v, flags, n, risk = verdict(text)
        print(f"{name}: {v} (sentences={n} risk={risk} flags={len(flags)})")
        for rule, s in flags:
            print(f"  FLAG {rule}: {s[:160]}")
        if v != "PASS":
            bad = 1
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv))
