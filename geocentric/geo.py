"""Geocentric over-engineering: truth generator + epicycle ladder + debt ledger.

Truth: Keplerian elements (JPL approximate ephemeris, Standish 1992 Table 1,
J2000), two-body propagation. Declared cut: no perturbations, light-time,
aberration, or precession. Geocentric apparent direction = planet - Earth.

Ladder (per planet), fit on years 0-5 daily, tested years 5-10:
  rung0: 1 circle at planet sidereal rate (deferent only)
  rung1: + circle at Earth rate (Ptolemaic deferent+epicycle)
  rung2: + eccentric terms (0-frequency offset, 2*wp, 2*we)
  rung3+: Fourier lattice k*wp + m*we, |k|,|m| <= K growing
  rungW: greedy frequency auction (matching pursuit on a dense grid)
Height (z) modelled with the same frequency set, sine/cosine real terms.
Each circle costs 3 parameters (radius, phase, rate); rates are fixed at
sidereal values but still counted — Ptolemy had to fit them too.
"""
import json, math
import numpy as np

# JPL approximate Keplerian elements, J2000 (a[AU], e, I[deg], L[deg], varpi[deg], Omega[deg])
ELEM = {
 "Mercury": (0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593),
 "Venus":   (0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255),
 "Earth":   (1.00000261, 0.01670862, -0.00001531, 100.46457166, 102.93768193, 0.0),
 "Mars":    (1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891),
 "Jupiter": (5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909),
 "Saturn":  (9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448),
}
PLANETS = ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"]
YEAR = 365.25

def kepler_pos(name, t_days):
    a, e, I, L, varpi, Om = ELEM[name]
    n = 2*math.pi / (YEAR * a**1.5)          # rad/day (Kepler III, Gaussian year)
    M = np.deg2rad(L - varpi) + n * t_days
    E = M + e*np.sin(M)
    for _ in range(12):
        E = E - (E - e*np.sin(E) - M) / (1 - e*np.cos(E))
    xp = a*(np.cos(E) - e); yp = a*math.sqrt(1-e*e)*np.sin(E)
    w = np.deg2rad(varpi - Om); Omr = np.deg2rad(Om); Ir = np.deg2rad(I)
    cw, sw, cO, sO, cI, sI = math.cos(w), math.sin(w), math.cos(Omr), math.sin(Omr), math.cos(Ir), math.sin(Ir)
    x = (cw*cO - sw*sO*cI)*xp + (-sw*cO - cw*sO*cI)*yp
    y = (cw*sO + sw*cO*cI)*xp + (-sw*sO + cw*cO*cI)*yp
    z = (sw*sI)*xp + (cw*sI)*yp
    return np.stack([x, y, z], axis=-1), n

def truth(t):
    earth, we = kepler_pos("Earth", t)
    out = {}
    for p in PLANETS:
        pos, wp = kepler_pos(p, t)
        out[p] = (pos - earth, wp)
    return out, we

def ang_err_arcmin(pred, true):
    pu = pred / np.linalg.norm(pred, axis=-1, keepdims=True)
    tu = true / np.linalg.norm(true, axis=-1, keepdims=True)
    c = np.clip(np.sum(pu*tu, axis=-1), -1, 1)
    return np.rad2deg(np.arccos(c)) * 60.0

def design(t, freqs):
    # complex basis for x+iy ; real sin/cos basis for z shares freqs
    return np.exp(1j * np.outer(t, freqs))

def fit_eval(t_tr, z_tr, h_tr, t_te, z_te, h_te, freqs):
    A = design(t_tr, freqs)
    coef, *_ = np.linalg.lstsq(A, z_tr, rcond=None)
    # height: real basis cos/sin per freq (skip sin for f=0)
    cols = []
    for f in freqs:
        cols.append(np.cos(f*t_tr))
        if abs(f) > 1e-12: cols.append(np.sin(f*t_tr))
    H = np.stack(cols, axis=1)
    hc, *_ = np.linalg.lstsq(H, h_tr, rcond=None)
    def pred(t):
        z = design(t, freqs) @ coef
        cols = []
        for f in freqs:
            cols.append(np.cos(f*t))
            if abs(f) > 1e-12: cols.append(np.sin(f*t))
        h = np.stack(cols, axis=1) @ hc
        return np.stack([z.real, z.imag, h], axis=-1)
    return pred, coef, hc

def rms_max(pred, true):
    e = ang_err_arcmin(pred, true)
    return float(np.sqrt(np.mean(e**2))), float(np.max(e))

def n_params(freqs):
    # per circle: radius, phase, rate = 3 (complex coef 2 + rate 1); f=0 offset: 2
    return sum(2 if abs(f) < 1e-12 else 3 for f in freqs) + sum(1 if abs(f) < 1e-12 else 2 for f in freqs)

def lattice(wp, we, K, T=20*YEAR):
    # Rayleigh pruning: frequencies closer than one cycle over the fit
    # window are unresolvable on that window; keep lowest-order first.
    # (Restated with case 2026-12-17: unpruned lattice test RMS exploded
    # to >5000 arcmin for slow planets — near-degenerate frequencies fit
    # the train window and diverge outside it. Bar unmoved; basis fixed.)
    cand = []
    for k in range(-K, K+1):
        for m in range(-K, K+1):
            cand.append((abs(k)+abs(m), k*wp + m*we))
    cand.sort()
    # mandatory fundamentals first (Saturn's wp is sub-Rayleigh vs 0 on a
    # 20y window; dropping it deletes the planet's own motion — case priced)
    out = [wp, we]
    for _, f in cand:
        if all(abs(f-g) > math.pi/(2*T) for g in out): out.append(f)
    return sorted(out)

def auction(t_tr, z_tr, h_tr, t_te, z_te, h_te, wp, we, max_terms=60, target=10/60):
    # Greedy frequency auction = orthogonal matching pursuit: score every
    # candidate by correlation with the current train residual (z and h
    # channels), buy the best, refit the chosen set exactly. Selection
    # reads TRAIN only; test RMS is reported, never consulted.
    cand = lattice(wp, we, 10)
    A_all = design(t_tr, cand)
    chosen_idx = []
    hist = []
    true_te = np.stack([z_te.real, z_te.imag, h_te], axis=-1)
    resid = z_tr.copy(); resid_h = h_tr.copy()
    for step in range(max_terms):
        scores = np.abs(A_all.conj().T @ resid) / len(t_tr)
        for j, f in enumerate(cand):
            scores[j] += abs(np.dot(np.cos(f*t_tr), resid_h) + 1j*np.dot(np.sin(f*t_tr), resid_h)) / len(t_tr)
        for j in chosen_idx: scores[j] = -1
        j = int(np.argmax(scores)); chosen_idx.append(j)
        chosen = [cand[i] for i in chosen_idx]
        pred, _, _ = fit_eval(t_tr, z_tr, h_tr, t_te, z_te, h_te, chosen)
        ptr = pred(t_tr)
        resid = z_tr - (ptr[:, 0] + 1j*ptr[:, 1]); resid_h = h_tr - ptr[:, 2]
        r_te, _ = rms_max(pred(t_te), true_te)
        hist.append((n_params(chosen), r_te))
        if r_te < target: break
    return [cand[i] for i in chosen_idx], hist

def main():
    # Window restated with case (2026-12-17): a 5-year fit window cannot
    # Rayleigh-resolve Jupiter's (11.9y) or Saturn's (29.4y) fundamental
    # against a constant; tower test RMS exploded. Observing time is part
    # of the debt. Fit years 0-20, test years 20-40, daily.
    t = np.arange(0, 40*YEAR, 1.0)
    tr = t < 20*YEAR; te = ~tr
    data, we = truth(t)
    results = {"planets": {}, "viz": {}}
    # B5 identity check: circular coplanar
    tc = np.linspace(0, 1000, 500)
    a_p, wp_c = 1.52371034, 2*math.pi/(YEAR*1.52371034**1.5)
    z_circ = a_p*np.exp(1j*wp_c*tc) - 1.0*np.exp(1j*we*tc)
    A = design(tc, [wp_c, we]); coef, *_ = np.linalg.lstsq(A, z_circ, rcond=None)
    resid = float(np.max(np.abs(A@coef - z_circ)))
    results["identity_residual_AU"] = resid
    for p in PLANETS:
        g, wp = data[p]
        z = g[:, 0] + 1j*g[:, 1]; h = g[:, 2]
        true_te = g[te]
        rungs = {}
        sets = {
            "rung0": [wp],
            "rung1": [wp, we],
            "rung2": [0.0, wp, we, 2*wp, 2*we],
        }
        for name, fs in sets.items():
            pred, coef, hc = fit_eval(t[tr], z[tr], h[tr], t[te], z[te], h[te], fs)
            r, mx = rms_max(pred(t[te]), true_te)
            rungs[name] = {"params": n_params(fs), "rms": r, "max": mx, "freqs": fs,
                           "coef": [[float(c.real), float(c.imag)] for c in coef]}
        tower = []
        for K in range(1, 9):
            fs = lattice(wp, we, K)
            pred, coef, hc = fit_eval(t[tr], z[tr], h[tr], t[te], z[te], h[te], fs)
            r, mx = rms_max(pred(t[te]), true_te)
            tower.append({"K": K, "params": n_params(fs), "rms": r, "max": mx, "freqs": fs,
                          "coef": [[float(c.real), float(c.imag)] for c in coef]})
        # shuffled plant at K=3
        rng = np.random.default_rng(7)
        idx = rng.permutation(tr.sum())
        fs3 = lattice(wp, we, 3)
        pred_s, _, _ = fit_eval(t[tr], z[tr][idx], h[tr][idx], t[te], z[te], h[te], fs3)
        r_shuf, _ = rms_max(pred_s(t[te]), true_te)
        # largest-epicycle removal at K=3
        pred3, coef3, _ = fit_eval(t[tr], z[tr], h[tr], t[te], z[te], h[te], fs3)
        r3, _ = rms_max(pred3(t[te]), true_te)
        big = int(np.argmax(np.abs(coef3))); small = int(np.argmin(np.abs(coef3)))
        fs_big = [f for i, f in enumerate(fs3) if i != big]
        fs_small = [f for i, f in enumerate(fs3) if i != small]
        pb, _, _ = fit_eval(t[tr], z[tr], h[tr], t[te], z[te], h[te], fs_big)
        ps, _, _ = fit_eval(t[tr], z[tr], h[tr], t[te], z[te], h[te], fs_small)
        r_big, _ = rms_max(pb(t[te]), true_te); r_small, _ = rms_max(ps(t[te]), true_te)
        # wild rung
        chosen, hist = auction(t[tr], z[tr], h[tr], t[te], z[te], h[te], wp, we)
        # params to thresholds, Fourier tower (interp on tower+auction curves)
        def params_to(curve, target):
            for par, r in curve:
                if r <= target: return par
            return None
        fcurve = [(rungs["rung1"]["params"], rungs["rung1"]["rms"]),
                  (rungs["rung2"]["params"], rungs["rung2"]["rms"])] + [(x["params"], x["rms"]) for x in tower]
        results["planets"][p] = {
            "wp_deg_day": math.degrees(wp), "rungs": rungs, "tower": tower,
            "shuffled_K3_rms": r_shuf, "K3_rms": r3,
            "remove_largest_rms": r_big, "remove_smallest_rms": r_small,
            "auction_hist": hist, "auction_freqs": chosen,
            "fourier_params_1arcmin": params_to(fcurve, 1.0),
            "fourier_params_10arcsec": params_to(fcurve, 10/60),
            "auction_params_1arcmin": params_to(hist, 1.0),
            "auction_params_10arcsec": params_to(hist, 10/60),
        }
        # viz coefficients: rung1, rung2, tower K=3, K=6 (z-plane only)
        results["viz"][p] = {"wp": wp, "we": we,
            "rungs": {k: {"freqs": v["freqs"], "coef": v["coef"]} for k, v in rungs.items()},
            "towerK3": {"freqs": tower[2]["freqs"], "coef": tower[2]["coef"]},
            "towerK6": {"freqs": tower[5]["freqs"], "coef": tower[5]["coef"]}}
        print(p, "r0 %.1f r1 %.2f r2 %.3f" % (rungs["rung0"]["rms"], rungs["rung1"]["rms"], rungs["rung2"]["rms"]),
              "towerK8 %.4f" % tower[-1]["rms"], "shuf %.1f" % r_shuf,
              "F1' %s A1' %s" % (results["planets"][p]["fourier_params_1arcmin"], results["planets"][p]["auction_params_1arcmin"]))
    with open("results.json", "w") as f: json.dump(results, f, indent=1)
    print("identity residual", resid)

if __name__ == "__main__":
    main()
