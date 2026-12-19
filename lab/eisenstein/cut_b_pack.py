"""Cut B: n unit circles in smallest enclosing circle, n=2..30.
Lattice truncations (offset-searched) vs optimizer (penalty + SLSQP polish,
seeded from lattice + noise restarts). Every claimed winner is verified by
checker.py logic imported here only for MEC during search; final verdicts
come from running checker.py as a separate process on saved JSON."""
import json, math, os, sys
import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
SQ3 = math.sqrt(3)

def mec_radius(P):
    # fast MEC via incremental Welzl-style boundary algorithm (search use only)
    P = [np.asarray(p, float) for p in P]
    def circle_from_2(a, b): return ((a+b)/2, np.linalg.norm(a-b)/2)
    def circle_from_3(a, b, c):
        A = np.array([[2*(b[0]-a[0]), 2*(b[1]-a[1])],[2*(c[0]-a[0]), 2*(c[1]-a[1])]])
        if abs(np.linalg.det(A)) < 1e-14: return None
        rhs = np.array([b@b-a@a, c@c-a@a]); ctr = np.linalg.solve(A, rhs)
        return (ctr, np.linalg.norm(a-ctr))
    def contains(circ, p): return circ is not None and np.linalg.norm(p-circ[0]) <= circ[1] + 1e-12
    circ = (P[0].copy(), 0.0)
    for i, p in enumerate(P):
        if contains(circ, p): continue
        circ = (p.copy(), 0.0)
        for j in range(i):
            q = P[j]
            if contains(circ, q): continue
            circ = circle_from_2(p, q)
            for k in range(j):
                r_ = P[k]
                if contains(circ, r_): continue
                c3 = circle_from_3(p, q, r_)
                circ = c3 if c3 is not None else circle_from_2(p, r_)
    return circ[1]

def lattice_truncation(n):
    e1 = np.array([2.0, 0.0]); e2 = np.array([1.0, SQ3])
    pts = []
    R = 8
    for a in range(-R, R+1):
        for b in range(-R, R+1):
            pts.append(a*e1 + b*e2)
    pts = np.array(pts)
    best = (1e18, None)
    # offset search inside fundamental cell + the three named centerings
    offsets = [np.array([0.0,0.0]), (e1+e2)/3, e1/2, e2/2, (e1+e2)*2/3]
    for u in np.linspace(0, 1, 9, endpoint=False):
        for v in np.linspace(0, 1, 9, endpoint=False):
            offsets.append(u*e1 + v*e2)
    for off in offsets:
        d = np.linalg.norm(pts - off, axis=1)
        idx = np.argsort(d)[:n]
        sel = pts[idx]
        r = mec_radius(sel) + 1.0
        if r < best[0]: best = (r, sel.copy())
    return best

def penalty_obj(x, n, wpen):
    P = x.reshape(n, 2)
    rad = np.linalg.norm(P, axis=1)
    # smooth max
    m = rad.max()
    smax = m + 0.02*math.log(np.exp((rad-m)/0.02).sum())
    pen = 0.0
    for i in range(n):
        d = np.linalg.norm(P[i+1:] - P[i], axis=1)
        pen += np.sum(np.clip(2.0-d, 0, None)**2)
    return smax + wpen*pen

def polish(P0):
    # SLSQP with vectorized constraints + analytic Jacobian (v2; v1 used
    # per-pair lambdas with finite differences and crawled)
    from scipy.optimize import NonlinearConstraint
    n = len(P0)
    pairs = [(i,j) for i in range(n) for j in range(i+1,n)]
    npair = len(pairs)
    def cons_fun(x):
        P = x[:-1].reshape(n,2); R = x[-1]
        g = np.empty(npair + n)
        for idx,(i,j) in enumerate(pairs):
            g[idx] = np.linalg.norm(P[i]-P[j]) - 2.0
        g[npair:] = R - 1.0 - np.linalg.norm(P, axis=1)
        return g
    def cons_jac(x):
        P = x[:-1].reshape(n,2)
        J = np.zeros((npair + n, 2*n + 1))
        for idx,(i,j) in enumerate(pairs):
            d = P[i]-P[j]; dist = max(np.linalg.norm(d), 1e-12)
            J[idx, 2*i:2*i+2] = d/dist
            J[idx, 2*j:2*j+2] = -d/dist
        for i in range(n):
            dist = max(np.linalg.norm(P[i]), 1e-12)
            J[npair+i, 2*i:2*i+2] = -P[i]/dist
            J[npair+i, -1] = 1.0
        return J
    nlc = NonlinearConstraint(cons_fun, 0, np.inf, jac=cons_jac)
    R0 = mec_radius(P0) + 1.0
    x0 = np.concatenate([P0.ravel(), [R0]])
    res = minimize(lambda x: x[-1], x0, method="SLSQP", constraints=[nlc],
                   options={"maxiter": 300, "ftol": 1e-12})
    P = res.x[:-1].reshape(n, 2)
    ok = True
    for i in range(n):
        for j in range(i+1, n):
            if np.linalg.norm(P[i]-P[j]) < 2 - 1e-9: ok = False
    return (mec_radius(P)+1.0, P) if ok else (1e18, P)

def optimize(n, seed_pts, restarts=10, seed=0):
    rng = np.random.default_rng(seed)
    best = polish(seed_pts)
    for t in range(restarts):
        scale = 0.35 if t < restarts//2 else 0.9
        P = seed_pts + rng.normal(0, scale, seed_pts.shape)
        x = P.ravel()
        for wpen in (5.0, 50.0, 500.0):
            res = minimize(penalty_obj, x, args=(n, wpen), method="L-BFGS-B",
                           options={"maxiter": 400})
            x = res.x
        cand = polish(x.reshape(n, 2))
        if cand[0] < best[0]: best = cand
    return best

PUBLISHED = {  # Packomania ratio R/r, equal circles in a circle, read 2026-12-17
 2:2.0000000000,3:2.1547005384,4:2.4142135624,5:2.7013016167,6:3.0000000000,
 7:3.0000000000,8:3.3047648710,9:3.6131259298,10:3.8130256314,11:3.9238044002,
 12:4.0296019301,13:4.2360679775,14:4.3284285549,15:4.5213569647,16:4.6154255949,
 17:4.7920337483,18:4.8637033051,19:4.8637033051,20:5.1223207370,21:5.2523174750,
 22:5.4397189591,23:5.5452042226,24:5.6516610918,25:5.7528243309,26:5.8281765369,
 27:5.9063978474,28:6.0149380974,29:6.1385979040,30:6.1977410709}

def main():
    results = {}
    wins = []
    for n in range(2, 31):
        lat_R, lat_P = lattice_truncation(n)
        opt_R, opt_P = optimize(n, lat_P, restarts=6 if n <= 20 else 5, seed=1000+n)
        beat = opt_R < lat_R - 1e-6
        if beat: wins.append(n)
        results[n] = {"lattice_R": lat_R, "opt_R": opt_R, "published_R": PUBLISHED[n],
                      "beat_lattice": bool(beat),
                      "positions": opt_P.tolist(), "lattice_positions": lat_P.tolist()}
        print(f"n={n:2d} lattice={lat_R:.6f} opt={opt_R:.6f} published={PUBLISHED[n]:.6f} "
              f"beat={beat} gap_to_pub={opt_R-PUBLISHED[n]:+.6f}", flush=True)
    json.dump(results, open(os.path.join(HERE, "cut_b_results.json"), "w"), indent=1)
    print(f"\nB2 wins (beat lattice): {wins}  count={len(wins)} (bar >=3)")

if __name__ == "__main__":
    main()
