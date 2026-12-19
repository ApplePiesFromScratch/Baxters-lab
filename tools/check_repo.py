#!/usr/bin/env python3
"""check_repo.py — Baxters-lab house check.

V: repo text files. G: read, count, compare. θ: README names V/G/θ and
tiers; every claim file under lab/ carries a falsifier/REFUSED/OPEN
marker; pulls carry provenance; plants must flip. Paths are
__file__-relative: verdict must not depend on cwd (RIGOR 8).
memory/ is exempt from the claim scan (bookmarks, checked by
journal.py); pulls/ is James's text (checked by provenance, not markers).
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARKERS = ("fals", "falsifier", "refused", "open")  # matched case-insensitively:
# a capitalised "Falsifier:" is the same word; case-only distinctions are
# the L4 conflation, not a claim difference (restated 2026-12-14, case:
# four lab READMEs failed C2 on capitalisation alone).
EXEMPT = {"LAB-README-orig.md"}  # historical lab README, kept as record

def check_readme_frame(text):
    return all(k in text for k in ("**V**", "**G**", "**θ**", "FORCED-on-cut", "falsifier"))

def check_claim_files(root):
    bad = []
    for p in sorted((root / "lab").rglob("*.md")):
        if p.name in EXEMPT:
            continue
        t = p.read_text(encoding="utf-8", errors="replace").lower()
        if not any(m in t for m in MARKERS):
            bad.append(str(p.relative_to(root)))
    return bad

def check_provenance(root):
    prov = root / "pulls" / "PROVENANCE.md"
    if not prov.exists():
        return False
    t = prov.read_text(encoding="utf-8")
    pulled = [p for p in (root / "pulls").rglob("*") if p.is_file() and p.name != "PROVENANCE.md"]
    return all(p.name in t for p in pulled)

def main():
    ok = True
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    c1 = check_readme_frame(readme)
    print(f"{'PASS' if c1 else 'FAIL'} C1 README names V/G/theta, tiers, falsifier")
    ok &= c1
    c1p = not check_readme_frame(readme.replace("**θ**", "**T**"))
    print(f"{'PASS' if c1p else 'FAIL'} C1-plant theta-stripped README flips C1")
    ok &= c1p
    bad = check_claim_files(ROOT)
    c2 = not bad
    print(f"{'PASS' if c2 else 'FAIL'} C2 every lab claim file carries falsifier/REFUSED/OPEN markers {bad if bad else ''}")
    ok &= c2
    tmp = ROOT / "lab" / "_plant_claim.md"
    tmp.write_text("This claim is definitely true and needs no check.\n")
    try:
        caught = "_plant_claim.md" in " ".join(check_claim_files(ROOT))
    finally:
        tmp.unlink()
    print(f"{'PASS' if caught else 'FAIL'} C2-plant markerless claim file is caught")
    ok &= caught
    c3 = check_provenance(ROOT)
    print(f"{'PASS' if c3 else 'FAIL'} C3 every pulled file named in pulls/PROVENANCE.md")
    ok &= c3
    # Sentinels (adopted 2026-12-15 from Nanolize, with the #16 lesson):
    # a run must prove its checks executed. PASS-sentinel: a known-good
    # input the frame check must accept. FAIL-sentinel: a known-bad input
    # it must refuse. Executed-count sentinel: the claim scan must have
    # read >0 files, else C2's PASS is vacuous ({} == {}).
    good = "**V** **G** **θ** FORCED-on-cut falsifier"
    s_pass = check_readme_frame(good)
    print(f"{'PASS' if s_pass else 'FAIL'} S-pass sentinel good input accepted")
    ok &= s_pass
    s_fail = not check_readme_frame("no frame here at all")
    print(f"{'PASS' if s_fail else 'FAIL'} S-fail sentinel bad input refused")
    ok &= s_fail
    n_scanned = sum(1 for p in (ROOT / "lab").rglob("*.md") if p.name not in EXEMPT)
    s_count = n_scanned > 0
    print(f"{'PASS' if s_count else 'FAIL'} S-count sentinel claim scan executed ({n_scanned} files)")
    ok &= s_count
    print("check_repo:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
