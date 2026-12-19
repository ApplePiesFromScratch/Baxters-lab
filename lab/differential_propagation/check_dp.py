"""Check script for the Differential Propagation instrument.
Runs sealed bars B1-B6 (SEAL.md) and prints verdicts. Exit 0 iff all pass.
Run from any cwd: paths are __file__-relative."""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import dp

results = {}


def verdict(name, ok, detail):
    print(f"{name}: {'PASS' if ok else 'FAIL'} — {detail}")
    results[name] = dict(pass_=bool(ok), detail=detail)
    return ok


def main():
    all_ok = True

    # B1 exact
    b1 = dp.b1(exact=True)
    radii = [b1[h]["radius"] for h in (0, 2, 5, 10)]
    speeds = [str(b1[h]["speed"]) for h in (0, 2, 5, 10)]
    ok = all(radii[i] > radii[i + 1] for i in range(3))
    all_ok &= verdict("B1 speed ordering", ok,
                      f"radii h=0,2,5,10 -> {radii}; speeds {speeds} cells/latch")
    results["B1"] = dict(radii=radii, speeds=speeds,
                         hist={str(h): b1[h]["hist"] for h in b1})

    # B2 exact
    b2 = dp.b2(exact=True)
    times = [b2[m]["latches"] for m in (0, 1, 2, 4, 8)]
    gains = [b2[m]["drag_gain"] for m in (0, 1, 2, 4, 8)]
    ok = (all(times[i] < times[i + 1] for i in range(4))
          and all(gains[i] < gains[i + 1] for i in range(4))
          and gains[0] == 0)
    all_ok &= verdict("B2 drag pricing", ok,
                      f"crossing latches m=0,1,2,4,8 -> {times}; "
                      f"slowdowns {[str(b2[m]['slowdown']) for m in b2]}; "
                      f"drag-load gains {[str(g) for g in gains]}")
    results["B2"] = dict(times=times, slowdowns=[str(b2[m]["slowdown"]) for m in b2],
                         gains=[str(g) for g in gains])

    # B3 float sweep (exact agreement priced in B6)
    s = dp.b3_sweep(exact=False)
    flat = {str(float(v)): dict(cascades=r["n_cascades"], h_max=float(r["h_max"]))
            for v, r in s["runs"].items()}
    vstar = s["vstar"]
    above_bounded = all(float(r["h_max"]) < 16 for v, r in s["runs"].items()
                        if vstar is not None and v >= vstar)
    ok = vstar is not None and s["last_cascade"] is not None and above_bounded
    all_ok &= verdict("B3 venting threshold", ok,
                      f"v*={vstar} (last cascade vent {s['last_cascade']}, "
                      f"width {s['width']}); above v* h_max<16: {above_bounded}; "
                      f"h_max by vent: " +
                      ", ".join(f"{k}:{v['h_max']:.1f}" for k, v in flat.items()))
    results["B3"] = dict(vstar=str(vstar), width=str(s["width"]), flat=flat)

    # B4 whirlpool at sealed params (vent=2) + plant + vent probe
    w = dp.b4_run(vent_enabled=True)
    w0 = dp.b4_run(vent_enabled=False)
    cm, rm, fm = float(w["center_mean"]), float(w["ring_mean"]), float(w["flux_mean"])
    outcome_a = cm < rm and fm > 0
    plant_a = float(w0["center_mean"]) < float(w0["ring_mean"]) and float(w0["flux_mean"]) > 0
    ok = not plant_a  # bar: measurement discriminates; (a) or priced (b)
    all_ok &= verdict("B4 whirlpool discrimination", ok,
                      f"sealed params vent=2: center {cm:.2f} ring {rm:.2f} flux {fm:.3f} "
                      f"-> outcome {'(a)' if outcome_a else '(b) priced'}; "
                      f"vent-off plant: center {float(w0['center_mean']):.1f} "
                      f"ring {float(w0['ring_mean']):.1f} flux {float(w0['flux_mean']):.3f} "
                      f"-> plant shows (a): {plant_a}")
    results["B4"] = dict(center=cm, ring=rm, flux=fm, outcome_a=outcome_a,
                         plant_center=float(w0["center_mean"]),
                         plant_ring=float(w0["ring_mean"]),
                         profiles={str(t): {str(k): float(v) for k, v in p.items()}
                                   for t, p in w["profiles"].items()},
                         center_hist=[float(x) for x in w["center_hist"]],
                         ring_hist=[float(x) for x in w["ring_hist"]])

    # B4 probe (exploration, not barred): vent sweep at drive 1
    probe = {}
    for vr in (2, 3, 4, 6, 8):
        f = dp.Field(n=41, exact=False)
        for y in range(41):
            for x in range(41):
                f.h[y][x] = 2.0
        c = 20
        mask = [[abs(x - c) <= 1 and abs(y - c) <= 1 for x in range(41)] for y in range(41)]
        ch, rh, fl = [], [], []
        for t in range(200):
            rec, tv, info = f.step(float(vr), 1.0, drive_mask=mask)
            vg = info.get("vented_grid")
            flux = 0.0
            for y in range(41):
                for x in range(41):
                    if vg[y][x] > 0 and abs(x - c) + abs(y - c) <= 5:
                        nb = dp.neighbours(x, y, 41, 41)
                        share = 0.6 * vg[y][x] / len(nb)
                        for (nx_, ny_) in nb:
                            if abs(nx_ - c) + abs(ny_ - c) > 5:
                                flux += share
            ch.append(sum(f.h[y][x] for y in range(41) for x in range(41)
                          if abs(x - c) <= 1 and abs(y - c) <= 1) / 9)
            rhv = [f.h[y][x] for y in range(41) for x in range(41)
                   if 6 <= abs(x - c) + abs(y - c) <= 8]
            rh.append(sum(rhv) / len(rhv))
            fl.append(flux)
        probe[vr] = dict(center=sum(ch[-50:]) / 50, ring=sum(rh[-50:]) / 50,
                         flux=sum(fl[-50:]) / 50, center_min=min(ch[-50:]))
    print("B4 probe (exploration): " + "; ".join(
        f"vent {vr}: center {p['center']:.2f} ring {p['ring']:.2f} flux {p['flux']:.2f}"
        for vr, p in probe.items()))
    results["B4_probe"] = {str(k): v for k, v in probe.items()}

    # B5 plants
    s1 = dp.b3_sweep(exact=False, cap_mode="incoherent")
    p1_flip = (vstar is not None and s1["runs"][vstar]["n_cascades"] > 0) or \
              (s1["width"] is not None and s["width"] is not None and s1["width"] >= 2 * s["width"]) or \
              s1["vstar"] is None
    all_ok &= verdict("B5-P1 incoherent field", p1_flip,
                      f"cascades at flat v*={vstar}: "
                      f"{s1['runs'][vstar]['n_cascades'] if vstar is not None else 'n/a'}; "
                      f"incoherent v*={s1['vstar']}")
    s2 = dp.b3_sweep(exact=False, cap_mode="static_shuffle")
    print(f"B5-P1 static shuffle (second reading): v*={s2['vstar']}; "
          f"cascades at vent 1.0: {s2['runs'][F(1)]['n_cascades']}, "
          f"h_max {float(s2['runs'][F(1)]['h_max']):.0f}")
    results["P1"] = dict(incoherent_vstar=str(s1["vstar"]), static_vstar=str(s2["vstar"]))

    # P2 load-free: h=0 everywhere, drive 0 -> drag computed genuinely zero
    f2 = dp.Field(n=41, exact=False)
    drag2 = 0.0
    casc2 = 0
    rec_hist, mean_hist, max_hist = [], [], []
    for t in range(300):
        rec, tv, info = f2.step(0.5, 0.0)
        drag2 += float(info["drag_total"])
        rec_hist.append(rec); mean_hist.append(f2.mean_h()); max_hist.append(f2.max_h())
    eps2 = dp.episodes(rec_hist, mean_hist, 8.0, max_history=max_hist)
    casc2 = sum(1 for e in eps2 if e["cascade"])
    rad30, _ = dp.b1_front(0, T=30, exact=False, delta_load=F(0))
    ok = casc2 == 0 and drag2 == 0.0 and rad30 == 30
    all_ok &= verdict("B5-P2 load-free", ok,
                      f"cascades {casc2}, drag total {drag2}, front radius T=30: {rad30}")
    results["P2"] = dict(cascades=casc2, drag=drag2, radius30=rad30)

    r3 = dp.b3_run(F(1, 2), exact=False, vent_enabled=False)
    ok = float(r3["h_max"]) > 80
    all_ok &= verdict("B5-P3 no reconfiguration", ok,
                      f"h_max {float(r3['h_max']):.1f} > 10*cap=80 (mud never breaks)")
    results["P3"] = dict(h_max=float(r3["h_max"]))

    # B6 exact/float agreement
    b1f = dp.b1(exact=False)
    radii_f = [b1f[h]["radius"] for h in (0, 2, 5, 10)]
    ok1 = radii_f == radii
    se = dp.b3_sweep(exact=True, n=21, T=150)
    sf = dp.b3_sweep(exact=False, n=21, T=150)
    ok2 = (se["vstar"] is not None and sf["vstar"] is not None
           and abs(se["vstar"] - sf["vstar"]) <= F(1, 10))
    all_ok &= verdict("B6 exact/float agreement", ok1 and ok2,
                      f"B1 radii float {radii_f} == exact {radii}: {ok1}; "
                      f"reduced B3 v* exact {se['vstar']} vs float {sf['vstar']}: {ok2}")
    results["B6"] = dict(b1_float=radii_f, vstar_exact=str(se["vstar"]),
                         vstar_float=str(sf["vstar"]))

    # 3D second cut (reported)
    r3d = {h0: dp.b1_3d(h0) for h0 in (0, 5, 10)}
    print(f"3D second cut: radii h=0,5,10 -> {[r3d[h] for h in (0,5,10)]} "
          f"(ordering holds: {r3d[0] > r3d[5] > r3d[10]})")
    results["B1_3D"] = {str(k): v for k, v in r3d.items()}

    out = Path(__file__).parent / "results.json"
    out.write_text(json.dumps(results, indent=1, default=str))
    print(f"\nOVERALL: {'PASS' if all_ok else 'FAIL'} (results -> {out})")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
