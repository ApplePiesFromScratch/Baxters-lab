"""Independent checker for Cut B. Written separately from the optimizer:
reads positions only, verifies pairwise separation, recomputes the
minimal enclosing circle by brute force over hull candidate circles.
Refuses (exit 2) any overlap > 1e-9."""
import json, math, sys
import numpy as np

def mec_bruteforce(P):
    # candidate MECs: defined by 2 points (diameter) or 3 points (circumcircle)
    best = (np.array([0.0,0.0]), 0.0)
    n = len(P)
    def consider(c, r):
        nonlocal best
        if r < best[1] or best[1] == 0.0:
            if all(np.linalg.norm(p-c) <= r + 1e-12 for p in P):
                best = (c, r)
    # hull-ish: just try all pairs/triples for n<=30 (435 + 4060 candidates, fine)
    for i in range(n):
        consider(P[i], 0.0)
        for j in range(i+1, n):
            c = (P[i]+P[j])/2; r = np.linalg.norm(P[i]-P[j])/2
            consider(c, r)
            for k in range(j+1, n):
                A = np.array([[2*(P[j][0]-P[i][0]), 2*(P[j][1]-P[i][1])],
                              [2*(P[k][0]-P[i][0]), 2*(P[k][1]-P[i][1])]])
                if abs(np.linalg.det(A)) < 1e-14: continue
                b = np.array([P[j]@P[j]-P[i]@P[i], P[k]@P[k]-P[i]@P[i]])
                c = np.linalg.solve(A, b); r = np.linalg.norm(P[i]-c)
                consider(c, r)
    return best

def check(P, radii=None):
    P = np.asarray(P, float); n = len(P)
    radii = np.ones(n) if radii is None else np.asarray(radii, float)
    worst = 1e9; worst_pair = None
    for i in range(n):
        for j in range(i+1, n):
            gap = np.linalg.norm(P[i]-P[j]) - (radii[i]+radii[j])
            if gap < worst: worst, worst_pair = gap, (i, j)
    if worst < -1e-9:
        return {"verdict": "REFUSED-overlap", "worst_gap": float(worst), "pair": worst_pair}
    if radii is None or np.allclose(radii, 1.0):
        c, r = mec_bruteforce(P)
        return {"verdict": "PASS", "worst_gap": float(worst), "R": float(r+1.0), "center": c.tolist()}
    # unequal: R = min_c max_i (|p_i-c| + r_i) via ternary-style search on coarse grid + refine
    from scipy.optimize import minimize
    f = lambda c: np.max(np.linalg.norm(P-c, axis=1) + radii)
    res = minimize(f, P.mean(axis=0), method="Nelder-Mead",
                   options={"xatol":1e-12, "fatol":1e-12, "maxiter":20000})
    return {"verdict": "PASS", "worst_gap": float(worst), "R": float(res.fun), "center": res.x.tolist()}

if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    out = check(data["positions"], data.get("radii"))
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["verdict"] == "PASS" else 2)
