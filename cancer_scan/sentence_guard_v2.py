#!/usr/bin/env python3
"""Sentence guard for REPORT_V2.md (seal V2-B8).

Flags risk sentences — sameness/forcing/verdict language — that carry
no cut, tier, procedure, or citation marker in the same sentence.
A guard run reading zero risk sentences is vacuous, never a pass.
Paths resolve from this file, never cwd.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

RISK = re.compile(
    r"(forces?|unique|exactly|identical|same\b|equivalent|proves?|proven|"
    r"verified|healthy|cancer|refus|always|never|every|all\b|none\b|"
    r"closed|pass\b|holds?\b|equals?)", re.IGNORECASE)
MARKER = re.compile(
    r"(cut|FORCED|EMPIRICAL|CONDITIONAL|OPEN|tier|witness|route|"
    r"\.py:\d+|scanner_v2|extract_ops|boundary_probes|witnessed|"
    r"enumeration|grid|plant|surface|billed|domain|probe|counts?|"
    r"guard|seal|V2-B\d|F-sample|CANCER|HEALTHY|PARTIAL|UNDESIGNATED)",
    re.IGNORECASE)


def guard(path):
    text = Path(path).read_text()
    # strip code fences and tables' separator rows; keep prose + table text
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    sentences = []
    for block in re.split(r"\n\s*\n", text):
        block = " ".join(block.split())
        if not block or block.startswith("#"):
            continue
        for sent in re.split(r"(?<=[.!?])\s+", block):
            sent = sent.strip(" |-")
            if len(sent) > 15:
                sentences.append(sent)
    risk, flagged = [], []
    for sent in sentences:
        if RISK.search(sent):
            risk.append(sent)
            if not MARKER.search(sent):
                flagged.append(sent)
    return {"sentences": len(sentences), "risk_sentences": len(risk),
            "flagged": flagged, "flag_count": len(flagged),
            "vacuous": len(risk) == 0}


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else str(HERE / "REPORT_V2.md")
    out = guard(target)
    print(json.dumps(out, indent=1))
    sys.exit(0 if not out["vacuous"] and out["flag_count"] == 0 else 1)
