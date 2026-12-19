"""Final verification: run checker.py as separate process on every Cut B winner;
plants B4b (overlap-permitted optimizer must be refused) and B4c (shuffled radii)."""
import json, math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(HERE, "cut_b_results.json")))

def run_checker(payload, name):
    path = os.path.join(HERE, f"_chk_{name}.json")
    json.dump(payload, open(path, "w"))
    r = subprocess.run([sys.executable, os.path.join(HERE, "checker.py"), path],
                       capture_output=True, text=True)
    os.remove(path)
    return r.returncode, json.loads(r.stdout)

print("== Independent checker on all Cut B winners ==")
verified_wins = []
mismatches = []
for ns, d in sorted(res.items(), key=lambda kv: int(kv[0])):
    n = int(ns)
    code, out = run_checker({"positions": d["positions"]}, f"n{n}")
    ok = (code == 0 and abs(out["R"] - d["opt_R"]) < 1e-6)
    if not ok: mismatches.append((n, code, out.get("R"), d["opt_R"]))
    if ok and d["beat_lattice"]: verified_wins.append(n)
print(f"checker-verified wins: {len(verified_wins)} {verified_wins}")
print(f"mismatches: {mismatches}")
print(f"B2 (bar >=3 verified wins): {'PASS' if len(verified_wins) >= 3 and not mismatches else 'FAIL'}")

print("\n== Plant B4b: overlap-permitted 'optimizer' must be refused ==")
# plant: take n=10 winner, shrink positions toward centroid by 8% -> smaller R, overlaps
P = np.array(res["10"]["positions"])
c = P.mean(axis=0)
plant = (c + (P - c) * 0.92).tolist()
code, out = run_checker({"positions": plant}, "plant_b4b")
print(f"plant verdict: {out} exit={code} -> {'PASS (refused)' if code == 2 else 'FAIL (not refused)'}")

print("\n== Plant B4c: shuffled radii (same total area) must not beat equal winner ==")
rng = np.random.default_rng(7)
results_c = []
for ns in ("10", "19", "30"):
    n = int(ns)
    P = np.array(res[ns]["positions"])
    w = rng.uniform(0.6, 1.4, n)
    radii = np.sqrt(n * w / w.sum())          # sum r^2 = n (same total area)
    rng.shuffle(radii)                          # shuffled assignment to positions
    # expand positions about centroid until feasible
    c = P.mean(axis=0)
    for s in np.linspace(1.0, 1.6, 601):
        Q = c + (P - c) * s
        feas = all(np.linalg.norm(Q[i]-Q[j]) >= radii[i]+radii[j] - 1e-12
                   for i in range(n) for j in range(i+1, n))
        if feas: break
    code, out = run_checker({"positions": Q.tolist(), "radii": radii.tolist()}, f"plant_c{ns}")
    dens_plant = n / out["R"]**2
    dens_equal = n / res[ns]["opt_R"]**2
    results_c.append(dens_plant < dens_equal)
    print(f"n={n}: plant R={out['R']:.4f} density={dens_plant:.4f} vs equal density={dens_equal:.4f} "
          f"-> {'plant loses (PASS)' if dens_plant < dens_equal else 'PLANT WINS (FAIL)'}")
print(f"B4c: {'PASS' if all(results_c) else 'FAIL'}")
