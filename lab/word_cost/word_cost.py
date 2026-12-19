#!/usr/bin/env python3
"""Word-cost meter — James's promotion-point rigor, as an instrument (2026-12-17).

James (2026-12-17): "run the rigor on every time nature, property, trait,
separation, boundary. Ask what the cost of that word is and what work is
doing in the philosophy you are observing. We grant nature without a thought
but its a category error. Taxonomy as intrinsic. We must always ask: where
was an output promoted to a primitive?"

Frame (named before build):
  V = sentences of a text after mention-stripping (quoted prose and fenced
      code are mentions, not uses; inline-code identifiers kept).
  G = three readings per target-word use:
      W-UNPRICED  a core word (nature, property, trait, separation,
                  boundary) or a cousin (essence, intrinsic, inherent,
                  substance, natural kind...) is USED with no cost marker
                  in the +-2 sentence window. A cost marker names what the
                  word freezes/hides, the procedure producing the reading,
                  the conditions/rate, or the price paid.
      W-PROMOTE   a promotion pattern installs an output as a primitive:
                  "by nature", "in its nature", "essentially", "intrinsic
                  to", "is a natural kind", "the boundary is" + a bare
                  adjective, "has the property of" with no procedure.
                  Promotion flags even inside a costed window only when no
                  promotion-point marker ("promoted", "output", "label",
                  "reading", "installed", "primitive") names it — naming
                  the promotion is the payment.
      W-COSTED    counted, not flagged: uses whose window pays.
  THETA = a sentence is REFUSED (flagged) when W-UNPRICED or W-PROMOTE
      fires. A text with zero target uses read is THETA-vacuous, never
      PASS: a meter that read nothing has priced nothing.

Scope honesty: this meter reads prose shape only. It cannot decide whether
a named procedure actually ran, or whether a "nature" claim is true. It
refuses uses whose cost no sentence in the window pays, and promotions no
sentence names. That is the mechanical half of James's question; the other
half — what work the word does in the philosophy — stays a reading a
person (or a podcast) must make, with the flags as its map.

Falsifier: a plant sentence granting nature unpriced passes unflagged, or
a costed sentence flags. Plants in check_word_cost.py carry both
directions, plus the vacuous case and the mention/use split.
Tier: EMPIRICAL (patterns from James's five words and the promotion
shapes named in the Metra Ep3 notes; not a grammar of English).
"""
import re
import sys
from pathlib import Path

CORE = r"(nature|property|properties|trait|traits|separation|separations|boundary|boundaries)"
COUSIN = (r"(essence|essential|essentially|intrinsic|intrinsically|inherent|"
          r"inherently|substance|natural kind|natural kinds|by nature|"
          r"in its nature|of its nature)")
TARGET = re.compile(rf"\b{CORE}\b|\b{COUSIN}\b", re.I)
CORE_ONLY = re.compile(rf"\b{CORE}\b", re.I)

COST_MARK = re.compile(
    r"\b(cost|costs|priced|price|pay|pays|paid|freezes|frozen|hides|hidden|"
    r"distinction|procedure|measured|measurement|conditions|rate|reading|"
    r"under|when|where|cut|label|output|promoted|promotion|primitives?|"
    r"installed|regularity|observed|observation|habit|again|breaks|"
    r"falsifier|refuses|refused|window|drawn|draw|draws|drawing|we draw|stipulated|"
    r"convention|chosen|threshold|budget)\b", re.I)

# Restatement 1 (2026-12-17, B1 plant case): "by its nature" slipped the
# "by nature" pattern — the possessive is the commonest grant shape.
# Restatement 2 (2026-12-17, B2 plant case): a definitional sentence
# ("By nature here I mean the measured regularity...") names its own
# procedure; the definition marker pays the promotion.
PROMOTE_PAT = re.compile(
    r"(\bby nature\b|\bby its nature\b|\bin its nature\b|\bof its nature\b|\bessentially\b|"
    r"\bintrinsic(ally)? to\b|\binherent(ly)? in\b|\bis a natural kind\b|"
    r"\bare natural kinds\b|\bthe nature of\b[^.]{0,40}\bis\b|"
    r"\bhas the property of\b|\bpossesses the property\b|"
    r"\b(boundary|separation) is (sharp|real|natural|given|fixed)\b|"
    r"\bnature (dictates|requires|demands|forbids|allows)\b)", re.I)

PROMOTE_NAMED = re.compile(
    r"\b(promoted|promotion|primitive|output|label|installed|reading|"
    r"output promoted|promote|i mean|we mean|here means|defined as|"
    r"definition)\b", re.I)


def strip_mentions(text):
    text = re.sub(r"```.*?```", " codeblockevidence ", text, flags=re.S)
    text = re.sub(r'"[^"]{2,}"', " ", text)
    text = re.sub(r"“[^”]{2,}”", " ", text)
    text = text.replace("`", "")
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("|")]
    return "\n".join(lines)


def sentences(text):
    flat = re.sub(r"\s+", " ", strip_mentions(text))
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9#*\-])", flat)
    return [p.strip() for p in parts if len(p.strip()) > 12]


def meter_text(text):
    """Return (flags, n_sentences, n_uses, n_core, n_costed).
    flags: (rule, word, sentence)."""
    sents = sentences(text)
    flags = []
    uses = 0
    core = 0
    costed = 0
    for i, s in enumerate(sents):
        lo = max(0, i - 2)
        window = " ".join(sents[lo:i + 3])
        hits = TARGET.findall(s)
        if not hits:
            continue
        uses += len(hits)
        core += len(CORE_ONLY.findall(s))
        paid = bool(COST_MARK.search(window))
        if paid:
            costed += len(hits)
        else:
            for h in hits:
                word = h if isinstance(h, str) else "".join(h)
                flags.append(("W-UNPRICED", word.strip(), s))
        if PROMOTE_PAT.search(s) and not PROMOTE_NAMED.search(window):
            flags.append(("W-PROMOTE", "promotion", s))
    return flags, len(sents), uses, core, costed


def verdict(text):
    flags, n, uses, core, costed = meter_text(text)
    if uses == 0:
        return "THETA-vacuous", flags, n, uses, core, costed
    if flags:
        return "REFUSED", flags, n, uses, core, costed
    return "PASS", flags, n, uses, core, costed


def main(argv):
    bad = 0
    for name in argv[1:]:
        text = Path(name).read_text(encoding="utf-8")
        v, flags, n, uses, core, costed = verdict(text)
        print(f"{name}: {v} (sentences={n} uses={uses} core={core} "
              f"costed={costed} flags={len(flags)})")
        for rule, word, s in flags:
            print(f"  FLAG {rule} [{word}]: {s[:160]}")
        if v != "PASS":
            bad = 1
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv))
