#!/usr/bin/env python3
"""train2.py — gym session 2, 2026-12-15. Raised levels + S6.

Sealed bars (before run, RIGOR 2):
 S1 sign ladder RAISED: n=4 at mag 500 and 5000, plus n=3 mag 5000;
    0 route errors; cofactor plant caught. (Lesson 01 second day.)
 S3 anchor SECOND DAY: levels 1-3 caught, level 4 anchor-only, clean
    passes — same bars as baseline, different day. (Lesson 03.)
 S6 cut discipline (new): cut_discipline.run() PASS — B1 clean OK,
    all 4 historical CUT-SLIP cases REFUSED, priced bridge OK,
    unpriced-bridge and stripped-cut plants REFUSED, non-vacuity
    counts ok>=3 refused>=6.
 S5 endurance RAISED: 2000 latches; residual grain 1/4096 <= grain
    1/1024 <= grain 1/8 ordering holds.
Verdict PASS only if all four pass. Failures recorded, never loosened.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sign_ladder, anchor_deadlift, cut_discipline, endurance

ROOT = pathlib.Path(__file__).resolve().parent

def session():
    r = {}
    errs = {}
    for n, mag in [(4, 500), (4, 5000), (3, 5000)]:
        done, e = sign_ladder.run_level(n, mag, trials=40, seed=2)
        errs[f"n{n}m{mag}"] = {"done": done, "errors": e}
    r["S1_raised"] = errs
    r["S1_plant_caught"] = sign_ladder.plant_caught()
    r["S1_pass"] = all(v["errors"] == 0 and v["done"] > 0 for v in errs.values()) and r["S1_plant_caught"]

    truth = anchor_deadlift.parse(anchor_deadlift.bill("equiv_graph_reading"))
    clean = anchor_deadlift.bill("equiv_graph_reading")
    caught = {lv: not anchor_deadlift.audit(anchor_deadlift.doctor(lv, clean, truth), truth) for lv in [1, 2, 3]}
    truth4 = dict(truth, axioms="[propext]")
    r["S3_caught"] = caught
    r["S3_level4_anchor_only"] = anchor_deadlift.parse(clean) == truth and not anchor_deadlift.audit(clean, truth4)
    r["S3_clean_passes"] = anchor_deadlift.audit(clean, truth)
    r["S3_pass"] = all(caught.values()) and r["S3_level4_anchor_only"] and r["S3_clean_passes"]

    s6 = cut_discipline.run()
    r["S6_counts"] = s6["counts"]
    r["S6_B2_refused"] = {k: v[0] for k, v in s6["B2"].items()}
    r["S6_pass"] = s6["pass"]

    res = {}
    for grain in [4096, 1024, 8]:
        _, residual = endurance.settle(2000, grain)
        res[grain] = float(residual)
    r["S5_residuals_2000"] = res
    r["S5_pass"] = res[4096] <= res[1024] <= res[8]

    r["verdict"] = "PASS" if all(r[k] for k in ["S1_pass", "S3_pass", "S6_pass", "S5_pass"]) else "FAIL"
    return r

def chart(r):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (760, 380), (16, 18, 24))
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Baxter gym - session 2 (2026-12-15): cut discipline", fill=(240, 220, 160))
    rows = [
        ("S1 raised errors (n4, mag5000)", r["S1_raised"]["n4m5000"]["errors"], 10),
        ("S6 clean compares OK", r["S6_counts"]["ok"], 10),
        ("S6 cross-cut REFUSED", r["S6_counts"]["refused"], 10),
        ("S5 residual grain1/8 x10", int(r["S5_residuals_2000"][8] * 10), 100),
        ("S5 residual grain1/4096 x10", int(r["S5_residuals_2000"][4096] * 10), 100),
    ]
    y = 60
    for label, val, scale in rows:
        d.text((20, y), label, fill=(200, 210, 225))
        w = int(360 * min(val, scale) / scale)
        d.rectangle([320, y, 320 + max(w, 2), y + 16], fill=(90, 170, 220))
        d.text((330 + max(w, 2), y), str(val), fill=(240, 220, 160))
        y += 44
    d.text((20, y + 10), f"verdict: {r['verdict']}  (bars sealed before run; S6 = lesson 06)", fill=(160, 230, 170))
    out = ROOT / "shots" / "session2.png"
    out.parent.mkdir(exist_ok=True)
    img.save(out)
    return out

if __name__ == "__main__":
    r = session()
    print(json.dumps(r, indent=1, default=str))
    with open(ROOT / "log.jsonl", "a") as f:
        f.write(json.dumps({"session": "2-2026-12-15", **r}, default=str) + "\n")
    print("chart:", chart(r))
