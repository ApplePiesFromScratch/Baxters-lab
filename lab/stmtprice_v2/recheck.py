#!/usr/bin/env python3
"""recheck.py — top-to-bottom rigor re-check of the whole StmtPrice line (2026-12-14).

James's instruction: "check with the rigor top to bottom again."

V = recorded verdicts and bills (stmtprice/lean_audit.txt,
    stmtprice/torture_lean_audit.txt, check headers, stmtprice_v2/lean/v2_lean_audit.txt)
    read against fresh readings.
G = every Python check re-run from lab root AND from /tmp (cwd must not move a
    verdict); fresh `lean` compiles; field-wise bill comparison anchored to
    the fresh compile (B11 discipline), with a non-vacuity bar: the parsed
    bill count must equal the BILL-line count on both sides.

RESTATEMENT (RIGOR 4), 2026-12-14, case B12 (parser-format kill): the first
run of this recheck compared bills with stmtprice2.parse_bills. R5-R7
"passed" and plants P1-P3 failed to flip. Cause: stmtprice2's _BILL regex
expects field order thms/defs/quot/axioms; Price.lean's #bill emits
axioms/ctors/types/defs/thms/recs/quot. The v2 parser reads ZERO bills from
real compiler output, so {} == {} passed vacuously. audit_ok2 itself fails
closed on real text (FAIL-no-bill), so v2's C11-C13 substring-soup verdicts
stand, but the recompile anchor was never exercised on real output: v2's
C11-C13 texts were hand-written in the parser's own order (RIGOR 8/10
case). The torture harness's parser has the correct order plus a non-None
guard, so F3/F4 stand. This recheck now parses order-insensitively with
the non-vacuity bar; the first run's vacuous R5-R7 stay on record in
RECHECK.md. The fix to stmtprice2.parse_bills is proposed in DRAFT.md, not
applied here: the artifact under recheck is not edited to pass (RIGOR 4/5).
θ = RIGOR 5: a verdict or bill that moves, in either direction, FAILS this
    recheck and is reported as a finding. Nothing is smoothed.

Sealed bars (written before the run, RIGOR 2):
 R1 v1 check_stmtprice.py: PASS 9/9 from lab root and from /tmp.
 R2 torture check_torture.py: harness PASS, exit 0, from both cwds.
 R3 v2 check_stmtprice2.py: 19 PASS lines + VERDICT PASS, from both cwds. (v2.2 restatement: C14 restated, C18/C19 added — Claude-review case.)
    (Restated 2026-12-15, case B12-fix: v2.1 applied the order-insensitive
    parser + executed-count sentinel, adding C16/C17; bar moved 15 -> 17. v2.2 (Claude-review case): C14 restated, C18/C19 added; bar 17 -> 19.
    and P4 restated below. The fix was applied under James's head-of-lab
    grant; PL-LEAN port remains James's call.)
 R4 realpairs run_realpairs.py: ALL PASS, from both cwds.
 R5 fresh compile StmtPrice.lean: clean; bills field-equal to lean_audit.txt.
 R6 fresh compile StmtPriceTorture.lean: clean; bills field-equal to
    torture_lean_audit.txt.
 R7 fresh compile lean/StmtPriceV2.lean: clean (no error, no sorryAx); bills
    field-equal to lean/v2_lean_audit.txt (the recorded anchor), and a second
    fresh compile agrees field-for-field (two-compile anchor).
 R8 PL-LEAN `git status --porcelain` empty (repos untouched).
Plants (each must flip its comparison to FAIL, else the comparison is vacuous):
 P1 recorded bill doctored in memory (thms+1) -> R5 comparison FAILs.
 P2 fresh text forged (axioms [propext] -> []) -> anchor comparison FAILs.
 P3 torture bills compared against v1's audit file -> FAILs (name-sensitive).
Falsifier for the whole recheck: any bar FAILs, or any plant does not flip.
"""
import os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent          # stmtprice_v2/
LAB = HERE.parent                                       # lab-baxter/
STMT = LAB / "stmtprice"
LEAN_DIR = HERE / "lean"
PLLEAN = pathlib.Path.home() / "workspace/james-repos/PL-LEAN"
sys.path.insert(0, str(HERE))
import re
import stmtprice2  # v2 parser kept for plant P4 (B12)

_FIELD = re.compile(r"(\w+)=\[([^\]]*)\]|(\w+)=(\d+)")
def parse_bills_real(text):
    """Order-insensitive field-wise parser for real #bill output.
    A BILL line must carry all seven fields or it does not parse."""
    bills = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("BILL "):
            continue
        name = line.split()[1]
        fields = {}
        for m in _FIELD.finditer(line):
            if m.group(1) is not None:
                fields[m.group(1)] = [a.strip() for a in m.group(2).split(",") if a.strip()]
            else:
                fields[m.group(3)] = int(m.group(4))
        if set(fields) == {"axioms", "ctors", "types", "defs", "thms", "recs", "quot"}:
            bills[name] = fields
    return bills

def bill_line_count(text):
    return sum(1 for ln in text.splitlines() if ln.strip().startswith("BILL "))

fails = []
def bar(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ("  " + detail if detail else ""))
    if not cond:
        fails.append(name)

def run_py(script, cwd, timeout=900):
    cp = subprocess.run([sys.executable, str(script)], cwd=str(cwd),
                        capture_output=True, text=True, timeout=timeout)
    return cp.returncode, cp.stdout + cp.stderr

def lean_compile(src, timeout=600):
    env = dict(os.environ)
    env["PATH"] = str(pathlib.Path.home() / ".elan/bin") + ":" + env.get("PATH", "")
    env["LEAN_PATH"] = str(PLLEAN / ".lake/build/lib/lean")
    cp = subprocess.run(["lean", str(src)], cwd="/tmp", env=env,
                        capture_output=True, text=True, timeout=timeout)
    return cp.returncode, cp.stdout + cp.stderr

def bills_equal(fresh_text, recorded_text):
    """Field-wise, name-sensitive comparison with non-vacuity bar.
    Returns (ok, diffs). An empty or partial parse is a FAIL, never equality."""
    fb, rb = parse_bills_real(fresh_text), parse_bills_real(recorded_text)
    diffs = []
    if len(fb) != bill_line_count(fresh_text) or len(fb) == 0:
        diffs.append(f"fresh parse vacuous/partial: {len(fb)} bills from {bill_line_count(fresh_text)} BILL lines")
    if len(rb) != bill_line_count(recorded_text) or len(rb) == 0:
        diffs.append(f"recorded parse vacuous/partial: {len(rb)} bills from {bill_line_count(recorded_text)} BILL lines")
    for name in sorted(set(fb) | set(rb)):
        if fb.get(name) != rb.get(name):
            diffs.append(f"{name}: fresh={fb.get(name)} recorded={rb.get(name)}")
    return (not diffs), diffs

print("=== R1-R4: Python checks, lab root and /tmp ===")
for tag, script, marker in [
    ("R1 v1", STMT / "check_stmtprice.py", "check_stmtprice: PASS (9/9)"),
    ("R2 torture", STMT / "check_torture.py", "check_torture harness: PASS"),
    ("R3 v2", HERE / "check_stmtprice2.py", "VERDICT: PASS"),
    ("R4 realpairs", HERE / "realpairs/run_realpairs.py", "ALL PASS"),
]:
    for cwd_name, cwd in [("lab", LAB), ("/tmp", pathlib.Path("/tmp"))]:
        rc, out = run_py(script, cwd)
        ok = (rc == 0 and marker in out)
        extra = ""
        if tag.startswith("R3"):
            n = sum(1 for ln in out.splitlines() if ln.startswith("PASS C"))
            ok = ok and n == 19
            extra = f"PASS-lines={n}"
        bar(f"{tag} from {cwd_name}", ok, f"rc={rc} {extra}".strip())

print("\n=== R5-R7: fresh Lean compiles vs recorded bills ===")
fresh = {}
for tag, src, audit in [
    ("R5 StmtPrice.lean", STMT / "StmtPrice.lean", STMT / "lean_audit.txt"),
    ("R6 StmtPriceTorture.lean", STMT / "StmtPriceTorture.lean", STMT / "torture_lean_audit.txt"),
    ("R7 StmtPriceV2.lean", LEAN_DIR / "StmtPriceV2.lean", LEAN_DIR / "v2_lean_audit.txt"),
]:
    if not src.exists():
        bar(f"{tag} source exists", False, f"missing {src}")
        continue
    rc, out = lean_compile(src)
    fresh[src.name] = out
    clean = (rc == 0 and "error" not in out and "sorryAx" not in out)
    bar(f"{tag} compiles clean", clean, f"rc={rc}")
    if not audit.exists():
        bar(f"{tag} recorded anchor exists", False, f"missing {audit}")
        continue
    ok, diffs = bills_equal(out, audit.read_text())
    bar(f"{tag} bills == recorded (RIGOR 5)", ok, "; ".join(diffs[:4]))

# R7 second compile: two-compile anchor
if (LEAN_DIR / "StmtPriceV2.lean").exists():
    rc2, out2 = lean_compile(LEAN_DIR / "StmtPriceV2.lean")
    ok, diffs = bills_equal(out2, fresh.get("StmtPriceV2.lean", ""))
    bar("R7b second fresh compile agrees field-for-field", rc2 == 0 and ok, "; ".join(diffs[:4]))

print("\n=== R8: repos untouched ===")
cp = subprocess.run(["git", "-C", str(PLLEAN), "status", "--porcelain"],
                    capture_output=True, text=True)
bar("R8 PL-LEAN git status clean", cp.returncode == 0 and cp.stdout.strip() == "",
    cp.stdout.strip()[:200])

print("\n=== Plants (each must flip) ===")
# P1: doctored recorded bill (thms+1) must FAIL the R5 comparison
rec5 = (STMT / "lean_audit.txt").read_text()
doctored = rec5.replace("thms=26", "thms=27", 1)
ok_p1, _ = bills_equal(fresh.get("StmtPrice.lean", ""), doctored)
bar("P1 doctored recorded bill flips R5 comparison", not ok_p1)
# P2: forged fresh axioms ([propext] -> []) must FAIL the R6 anchor comparison
fresh6 = fresh.get("StmtPriceTorture.lean", "")
forged = fresh6.replace("axioms=[propext]", "axioms=[]", 1)
ok_p2, _ = bills_equal(forged, (STMT / "torture_lean_audit.txt").read_text())
bar("P2 forged fresh axioms flip R6 anchor comparison", not ok_p2 and forged != fresh6)
# P3: torture bills vs v1 audit must FAIL (name-sensitive, not vacuous)
ok_p3, _ = bills_equal(fresh6, rec5)
bar("P3 cross-file comparison flips (name-sensitive)", not ok_p3)
# P4 (B12, restated 2026-12-15): the v2 parser read 0 real bills; v2.1's
# order-insensitive parser must now read all 4 and agree with the real
# parser field-for-field. The plant flipped when the fix landed, exactly
# as its case predicted; this restatement is RIGOR 4 with the case named.
_v21 = stmtprice2.parse_bills(rec5)
_real4 = {k: {"thms": v["thms"], "defs": v["defs"], "quot": v["quot"], "axioms": v["axioms"]}
          for k, v in parse_bills_real(rec5).items()}
bar("P4 B12 closed: v2.1 parser reads 4 real bills, agrees with real parser",
    len(_v21) == 4 and _v21 == _real4,
    f"v2.1 parser={len(_v21)} real parser={len(parse_bills_real(rec5))} agree={_v21 == _real4}")

print("\nRECHECK VERDICT:", "PASS" if not fails else f"FAIL {fails}")
sys.exit(0 if not fails else 1)
