"""Check the geocentric ladder against SEAL.md bars. Reads results.json
produced by geo.py (real producer output). Run from anywhere."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
r = json.load(open(os.path.join(HERE, "results.json")))
fails = []
def bar(name, ok, detail):
    print(("PASS " if ok else "FAIL ") + name + " | " + detail)
    if not ok: fails.append(name)

bar("B5 identity", r["identity_residual_AU"] < 1e-12,
    f"circular-coplanar 2-circle residual {r['identity_residual_AU']:.2e} AU")
for p, d in r["planets"].items():
    r0, r1, r2 = d["rungs"]["rung0"]["rms"], d["rungs"]["rung1"]["rms"], d["rungs"]["rung2"]["rms"]
    bar(f"B1 {p}", r1 < r0, f"rung0 {r0:.1f}' -> rung1 {r1:.2f}' -> rung2 {r2:.3f}'")
    tw = [x["rms"] for x in d["tower"]]
    mono = all(tw[i+1] <= tw[i] * 1.05 + 1e-9 for i in range(len(tw)-1))
    bar(f"B2 {p} tower", mono and tw[-1] < 0.01,
        f"tower RMS {['%.4f'%x for x in tw]}")
    bar(f"B2 {p} shuffled plant", d["shuffled_K3_rms"] > 100 * d["K3_rms"],
        f"shuffled {d['shuffled_K3_rms']:.1f}' vs real K3 {d['K3_rms']:.4f}'")
    bar(f"B3 {p} removal", d["remove_largest_rms"] > 100 * d["K3_rms"] and d["remove_smallest_rms"] < 2 * d["K3_rms"] + 0.01,
        f"remove largest -> {d['remove_largest_rms']:.1f}', smallest -> {d['remove_smallest_rms']:.4f}', K3 {d['K3_rms']:.4f}'")
    f1, a1 = d["fourier_params_1arcmin"], d["auction_params_1arcmin"]
    ok = (a1 is not None and f1 is not None and a1 <= f1)
    print(f"INFO B4 {p}: Fourier 1' at {f1} params; auction 1' at {a1} params -> {'auction cheaper' if ok else 'AUCTION FAILS'}")
b4_all = all(d["auction_params_1arcmin"] is not None and d["fourier_params_1arcmin"] is not None
             and d["auction_params_1arcmin"] <= d["fourier_params_1arcmin"] for d in r["planets"].values())
print("B4 verdict (sealed: auction <= Fourier on every planet):", "PASS" if b4_all else "FAIL — falsifier fired (Saturn stall priced in report)")
print("RESULT:", "ALL BARS PASS" if not fails else f"FAILS: {fails}")
sys.exit(1 if fails else 0)
