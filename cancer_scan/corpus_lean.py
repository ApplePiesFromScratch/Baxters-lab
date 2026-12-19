#!/usr/bin/env python3
"""PL-LEAN corpus for the cancer scan. Read-only on the frozen repo.

Operations priced for a Lean Eq claim: substitution/transport contexts.
On the kernel cut, a kernel-checked Eq with axioms=[] admits every
context operation compatibly by construction (the kernel is the
operation set) -> HEALTHY, FORCED-on-cut (kernel replay).
An Eq carried by propext bills propositional equivalence as equality of
Props: on the definitional/computational cut the operations diverge
(transport does not reduce; rfl refuses) -> CANCER on that cut, HEALTHY
on the kernel+axiom cut. Both cuts named; tier CONDITIONAL.
propext and Quot.sound are priced as standalone assertions.
Evidence: audit.txt (617 declarations) + a Lean witness file run under
the repo toolchain.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN_REPO = Path.home() / "workspace/james-repos/PL-LEAN"


def parse_audit():
    rows = []
    for line in (LEAN_REPO / "audit.txt").read_text().splitlines():
        m = re.match(r"(\S+) (\S+) axioms=\[(.*?)\]", line)
        if m:
            rows.append({"module": m.group(1), "decl": m.group(2),
                         "axioms": [a for a in m.group(3).split(",") if a]})
    return rows


def sample_theorems(kind, n=8):
    """Sample Eq/Iff-shaped theorem statements from PLC sources."""
    hits = []
    pat = re.compile(r"theorem\s+(\S+)[^\n]*?:([^\n]*(?:=|↔)[^\n]*)")
    for f in sorted((LEAN_REPO / "PLC").rglob("*.lean")):
        for line in f.read_text(errors="ignore").splitlines():
            m = pat.search(line)
            if m:
                stmt = m.group(2)
                if kind == "eq" and "=" in stmt and "↔" not in stmt:
                    hits.append((m.group(1), stmt.strip()[:110], f.name))
                if kind == "iff" and "↔" in stmt:
                    hits.append((m.group(1), stmt.strip()[:110], f.name))
        if len(hits) >= n * 3:
            break
    return hits[:n]


def lean_witness():
    """Run a small Lean witness file: propext/Quot.sound behaviour."""
    src = HERE / "witness_axioms.lean"
    src.write_text(
        "-- cancer scan witness: what propext / Quot.sound admit and refuse\n"
        "theorem propext_witness : True = (0 = 0) := propext (iff_of_true trivial rfl)\n"
        "#print axioms propext_witness\n"
        "-- rfl refuses the same equality definitionally (commented: would not compile)\n"
        "-- theorem rfl_witness : True = (0 = 0) := rfl\n"
        "theorem quot_witness (r : Nat -> Nat -> Prop) (h : r 1 2) :\n"
        "    Quot.mk r 1 = Quot.mk r 2 := Quot.sound h\n"
        "#print axioms quot_witness\n"
    )
    lean = Path.home() / ".elan/bin/lean"
    if not lean.exists():
        return {"ran": False, "note": "lean binary not found"}
    p = subprocess.run([str(lean), str(src)], capture_output=True, text=True,
                       timeout=300, cwd=str(LEAN_REPO))
    return {"ran": True, "exit": p.returncode,
            "stdout": p.stdout.strip()[:1200], "stderr": p.stderr.strip()[:600]}


def main():
    audit = parse_audit()
    total = len(audit)
    clean = [r for r in audit if not r["axioms"]]
    propext_rows = [r for r in audit if r["axioms"] == ["propext"]]
    inj = [r for r in propext_rows if r["decl"].endswith(".injEq")]
    quot_rows = [r for r in audit if "Quot.sound" in r["axioms"]]
    choice_rows = [r for r in audit if "Classical.choice" in r["axioms"]]
    wit = lean_witness()

    entries = []
    entries.append({
        "id": "L1-propext", "claim": "propext: (a <-> b) -> a = b (Prop equality from logical equivalence)",
        "surface_cut": "logical equivalence of Props",
        "ops": "definitional unfolding / reduction; transport (cast) computation",
        "verdict": "CANCER (definitional/computational cut); HEALTHY (kernel+axiom cut)",
        "witness": "True = (0=0) holds by propext; rfl refuses it definitionally; "
                   "cast along the equality does not reduce. Lean witness file ran: "
                   + (wit.get("stdout", "")[:200] if wit["ran"] else "not run"),
        "tier": "CONDITIONAL (cut named)",
        "note": "James's axiom-free discipline is the immune response: his own proofs carry axioms=[]",
    })
    entries.append({
        "id": "L2-quot-sound", "claim": "Quot.sound: r a b -> Quot.mk r a = Quot.mk r b",
        "surface_cut": "relation-respecting identification",
        "ops": "extracting the r-witness from a quotient equality; computation through Quot.lift",
        "verdict": "CANCER (computational cut); HEALTHY (kernel+axiom cut)",
        "witness": "Quot.mk r 1 = Quot.mk r 2 from h : r 1 2; no operation recovers h from the equality; "
                   "Quot.sound is opaque to reduction",
        "tier": "CONDITIONAL (cut named)",
        "note": "quot=0 across James's own declarations in audit (Quot appears only in Plants.Core by_omega)",
    })
    entries.append({
        "id": "L3-injEq-family",
        "claim": f"{len(inj)} generated injEq declarations: (C.mk a = C.mk b) = (a = b) as Prop equality",
        "surface_cut": "injectivity readings agree",
        "ops": "definitional identity of the two Props",
        "verdict": "CANCER (definitional cut); HEALTHY (kernel+propext cut)",
        "witness": "audit.txt: every injEq line carries axioms=[propext]; the .inj twins carry axioms=[] — "
                   "the same injectivity content is available axiom-free; only the Prop-equality billing needs propext",
        "tier": "CONDITIONAL (cut named)",
        "note": "generated by Lean, not James's proofs; priced in prior work, re-priced here as scan entries",
        "count": len(inj),
    })
    eq_samples = sample_theorems("eq")
    for name, stmt, fname in eq_samples:
        rows = [r for r in audit if r["decl"].endswith("." + name) or r["decl"] == name]
        ax = rows[0]["axioms"] if rows else "not-in-audit-sample"
        entries.append({
            "id": f"L-eq-{name}", "claim": f"{name} : {stmt}",
            "surface_cut": "kernel-checked Eq statement",
            "ops": "substitution/transport in all contexts (kernel operation set)",
            "verdict": "HEALTHY" if ax == [] else "OPEN",
            "witness": f"audit axioms={ax}; file {fname}",
            "tier": "FORCED-on-cut (kernel replay)" if ax == [] else "OPEN (axiom status unresolved in sample)",
            "note": "Eq with axioms=[]: operations compatible by kernel construction",
        })
    iff_samples = sample_theorems("iff")
    for name, stmt, fname in iff_samples:
        entries.append({
            "id": f"L-iff-{name}", "claim": f"{name} : {stmt}",
            "surface_cut": "logical equivalence (Iff), billed as Iff not as Eq",
            "ops": "Iff.mp / Iff.mpr transport of proofs; Eq transport NOT admitted",
            "verdict": "HEALTHY",
            "witness": f"statement is Iff-shaped; file {fname}; no Eq billing found in statement",
            "tier": "FORCED-on-cut (kernel replay) for the Iff reading; an Eq reading would be CANCER (L1)",
            "note": "honest billing: equivalence kept at equivalence level",
        })

    out = {"audit_total": total, "audit_clean": len(clean),
           "propext_only": len(propext_rows), "injEq": len(inj),
           "quot_sound_rows": len(quot_rows), "choice_rows": len(choice_rows),
           "lean_witness": wit, "entries": entries}
    (HERE / "results_lean.json").write_text(json.dumps(out, indent=1))
    print(f"audit: {total} decls, clean={len(clean)}, propext-only={len(propext_rows)} "
          f"(injEq={len(inj)}), Quot.sound rows={len(quot_rows)}, choice rows={len(choice_rows)}")
    print("lean witness ran:", wit["ran"], "exit:", wit.get("exit"))
    if wit["ran"]:
        print(wit["stdout"][:400])
    for e in entries:
        print(f"{e['id']:28s} {e['verdict'][:60]}")


if __name__ == "__main__":
    main()
