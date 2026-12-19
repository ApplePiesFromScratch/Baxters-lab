#!/usr/bin/env python3
"""Framework corpus for the cancer scan. Read-only on the frozen repo.

Extracts equivalence-shaped claims from carriers/carrierlib/checks/*.py
(294-claim corpus), samples them, and prices each: operations are the
carrier check operations; where the operation set cannot be enumerated
from the claim text within budget the verdict is OPEN (not health).
Two entries carry exact mechanical witnesses computed here:
  F-CL2: "demanding an involutive NOT with no fixed point forces
         V={0,1} uniquely" — pair-swap NOT on V={0,1,2,3} is a witness
         against the unscoped billing (prior priced case, recomputed).
  F-MODAL: 530 = 2+16+512 frame count — exact arithmetic identity.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FW = Path.home() / "workspace/james-repos/framework"
CHECKS = FW / "carriers/carrierlib/checks"

EQ_WORDS = re.compile(
    r"(=|equiv|identical|same as|isomorph|iff|exactly|unique|forces|equals)",
    re.IGNORECASE)


CARRIERS = FW / "carriers/carriers"


def extract_claims():
    """Claims live as dict(claim=...) records in carriers/*.py (294-claim
    corpus); insights carry equivalence-shaped sentences too."""
    claims = []
    for f in sorted(CARRIERS.glob("*.py")):
        text = f.read_text(errors="ignore")
        for m in re.finditer(r'claim="([^"]+)"', text):
            claims.append({"file": f.name, "text": m.group(1), "kind": "claim"})
        for m in re.finditer(r'insight=\((.*?)\)', text, re.S):
            body = " ".join(re.findall(r'"([^"]*)"', m.group(1)))
            for sent in re.split(r"(?<=[.;])\s+", body):
                if len(sent) > 25:
                    claims.append({"file": f.name, "text": sent.strip(),
                                   "kind": "insight"})
    eq = [c for c in claims if EQ_WORDS.search(c["text"])]
    return claims, eq


def cl2_witness():
    V = [0, 1, 2, 3]
    NOT = {0: 1, 1: 0, 2: 3, 3: 2}
    involutive = all(NOT[NOT[v]] == v for v in V)
    fixed_free = all(NOT[v] != v for v in V)
    return {"V": V, "NOT": NOT, "involutive": involutive,
            "fixed_point_free": fixed_free,
            "reading": "involutive + fixed-point-free holds on |V|=4, so the "
                       "unscoped 'forces V={0,1} uniquely' billing diverges from "
                       "the construction-scoped reading"}


def main():
    all_claims, claims = extract_claims()
    # deterministic sample: every k-th to land ~12, spread across files
    step = max(1, len(claims) // 12)
    sample = claims[::step][:12]
    entries = []
    wit = cl2_witness()
    entries.append({
        "id": "F-CL2-involutive-not",
        "claim": "Demanding an involutive NOT with no fixed point forces V={0,1} uniquely (unscoped billing in carriers/CATALOG.md:19 etc.)",
        "surface_cut": "construction-scoped reading (CL2's own dials) agrees",
        "ops": "apply the two demands (involutive, fixed-point-free) to candidate V/NOT pairs",
        "verdict": "CANCER" if wit["involutive"] and wit["fixed_point_free"] else "OPEN",
        "witness": json.dumps(wit),
        "tier": "FORCED-on-cut (witness recomputed here; prior priced case 2026-12-17)",
        "note": "construction-scoped uniqueness billed in unscoped forcing language; "
                "corrected sentence waits for James/Claude (repo frozen)",
    })
    entries.append({
        "id": "F-MODAL-530",
        "claim": "modal frames = 530 = 2+16+512",
        "surface_cut": "arithmetic",
        "ops": "exact integer addition",
        "verdict": "HEALTHY" if 2 + 16 + 512 == 530 else "CANCER",
        "witness": "2+16+512=530 exact; prior work: the 585 figure in 10 framework files is a frozen count no procedure returns — priced separately, not this entry",
        "tier": "FORCED-on-cut",
        "note": "count identity with procedure named",
    })
    for i, c in enumerate(sample):
        entries.append({
            "id": f"F-sample-{i:02d}-{c['file']}",
            "claim": c["text"],
            "surface_cut": "claim text as written in carrier check docstring",
            "ops": "carrier check operations (not enumerable from claim text within scan budget)",
            "verdict": "OPEN",
            "witness": "no incompatibility exhibited; operation set incomplete -> OPEN, not health",
            "tier": "OPEN",
            "note": "closing route: enumerate the carrier's operations from its check code and hunt",
        })
    out = {"claims_total": len(all_claims), "claims_extracted": len(claims),
           "sampled": len(sample), "entries": entries}
    (HERE / "results_framework.json").write_text(json.dumps(out, indent=1))
    print(f"claim/insight records: {len(all_claims)}; equivalence-shaped: {len(claims)}; sampled {len(sample)}")
    for e in entries:
        print(f"{e['id']:36s} {e['verdict'][:40]}")


if __name__ == "__main__":
    main()
