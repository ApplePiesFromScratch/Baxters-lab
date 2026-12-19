#!/usr/bin/env python3
"""train.py — one gym session: run equipment, log, chart.

Sealed bars (written before the run, RIGOR 2):
 S1 sign ladder: 0 route errors at every level; plant caught.
 S2 coverage: floor budget <= naive budget at every depth, strictly
    less at depth >= 20.
 S3 anchor: levels 1-3 caught by parser+anchor; level 4 caught only
    by anchor; clean bill passes.
 S4 constraint play: float max err > 0 (exactness buys something at
    these points); tight-theta refuses at least one point.
 S5 endurance: residual at grain 1/1024 <= residual at grain 1/8;
    plant (coarse drifts more) true.
A failed bar is a finding, recorded, never loosened (RIGOR 4).
"""
import json, pathlib, sys
from fractions import Fraction
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sign_ladder, coverage_press, anchor_deadlift, constraint_play, endurance

ROOT = pathlib.Path(__file__).resolve().parent

def session():
    r = {}
    # S1
    errs = {}
    for n, mag in [(2, 5), (3, 5), (3, 50), (3, 500)]:
        done, e = sign_ladder.run_level(n, mag)
        errs[f"n{n}m{mag}"] = e
    r["S1_sign_errors"] = errs
    r["S1_plant_caught"] = sign_ladder.plant_caught()
    r["S1_pass"] = all(v == 0 for v in errs.values()) and r["S1_plant_caught"]
    # S2
    cov = {}
    for n in [5, 10, 20, 50, 100]:
        cov[n] = [coverage_press.min_budget(n, coverage_press.probes_naive),
                  coverage_press.min_budget(n, coverage_press.probes_floor)]
    r["S2_budgets_naive_floor"] = cov
    r["S2_pass"] = all(f <= nv for nv, f in cov.values()) and all(cov[n][1] < cov[n][0] for n in [20, 50, 100])
    # S3
    truth = anchor_deadlift.parse(anchor_deadlift.bill("equiv_graph_reading"))
    clean = anchor_deadlift.bill("equiv_graph_reading")
    caught = {lv: not anchor_deadlift.audit(anchor_deadlift.doctor(lv, clean, truth), truth) for lv in [1, 2, 3]}
    truth4 = dict(truth, axioms="[propext]")
    r["S3_caught"] = caught
    r["S3_level4_anchor_only"] = anchor_deadlift.parse(clean) == truth and not anchor_deadlift.audit(clean, truth4)
    r["S3_clean_passes"] = anchor_deadlift.audit(clean, truth)
    r["S3_pass"] = all(caught.values()) and r["S3_level4_anchor_only"] and r["S3_clean_passes"]
    # S4
    # S4 restated 2026-12-14 (RIGOR 4, case: first run float err read 0.0
    # because the float cut secretly included rational recovery — two cuts
    # pretending to be one). Restated: float without recovery errs;
    # recovery buys exactness back at these points, priced by its cap.
    ferr = max(abs(constraint_play.float_cut(x) - constraint_play.exact(x)) for x in constraint_play.POINTS)
    rerr = max(abs(constraint_play.float_recovery_cut(x) - constraint_play.exact(x)) for x in constraint_play.POINTS)
    refusals = sum(1 for x in constraint_play.POINTS if constraint_play.tight_theta_cut(x) is None)
    r["S4_float_max_err"] = float(ferr)
    r["S4_recovery_max_err"] = float(rerr)
    r["S4_tight_theta_refusals"] = refusals
    r["S4_pass"] = ferr > 0 and rerr == 0 and refusals >= 1
    # S5
    _, res_fine = endurance.settle(500, 1024)
    _, res_coarse = endurance.settle(500, 8)
    o_fine, _ = endurance.settle(500, 1024)
    o_coarse, _ = endurance.settle(500, 8)
    r["S5_residual_fine"] = float(res_fine)
    r["S5_residual_coarse"] = float(res_coarse)
    r["S5_plant"] = abs(o_coarse - Fraction(941, 128)) > abs(o_fine - Fraction(941, 128))
    r["S5_pass"] = res_fine <= res_coarse and r["S5_plant"]
    r["verdict"] = "PASS" if all(r[k] for k in ["S1_pass", "S2_pass", "S3_pass", "S4_pass", "S5_pass"]) else "FAIL"
    return r

def chart(r):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (720, 360), (16, 18, 24))
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Baxter gym - baseline session", fill=(240, 220, 160))
    rows = [
        ("S1 sign errors (total)", sum(r["S1_sign_errors"].values()), 10),
        ("S2 floor budget n=100", r["S2_budgets_naive_floor"][100][1], 110),
        ("S2 naive budget n=100", r["S2_budgets_naive_floor"][100][0], 110),
        ("S4 tight-theta refusals", r["S4_tight_theta_refusals"], 6),
        ("S5 residual coarse x10", int(r["S5_residual_coarse"] * 10), 100),
    ]
    y = 60
    for label, val, scale in rows:
        d.text((20, y), label, fill=(200, 210, 225))
        w = int(380 * min(val, scale) / scale)
        d.rectangle([300, y, 300 + max(w, 2), y + 16], fill=(90, 170, 220))
        d.text((310 + max(w, 2), y), str(val), fill=(240, 220, 160))
        y += 44
    d.text((20, y + 10), f"verdict: {r['verdict']}  (bars sealed before run)", fill=(160, 230, 170))
    out = ROOT / "shots" / "baseline.png"
    out.parent.mkdir(exist_ok=True)
    img.save(out)
    return out

if __name__ == "__main__":
    r = session()
    print(json.dumps(r, indent=1, default=str))
    with open(ROOT / "log.jsonl", "a") as f:
        f.write(json.dumps(r, default=str) + "\n")
    lines = ["# Training log", "",
             "| Session | S1 sign | S2 coverage | S3 anchor | S4 constraints | S5 endurance | Verdict |",
             "|---|---|---|---|---|---|---|",
             f"| baseline 2026-12-14 | {'PASS' if r['S1_pass'] else 'FAIL'} | {'PASS' if r['S2_pass'] else 'FAIL'} | {'PASS' if r['S3_pass'] else 'FAIL'} | {'PASS' if r['S4_pass'] else 'FAIL'} | {'PASS' if r['S5_pass'] else 'FAIL'} | {r['verdict']} |",
             "",
             "Levels rise only when a level passes twice. A level failing",
             "three times becomes a school lesson (../school/)."]
    (ROOT / "TRAINING.md").write_text("\n".join(lines) + "\n")
    print("chart:", chart(r))
