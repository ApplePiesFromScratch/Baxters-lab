import numpy as np, json
from engine import area_profile, measure_formants

TARGETS = {"a": (730, 1090), "i": (270, 2290), "u": (300, 870)}
rng = np.random.default_rng(7)

def err(params, tgt):
    A = area_profile(params)
    F1, F2, F3, *_ = measure_formants(A)
    if F1 is None or F2 is None:
        return 9.9, (F1, F2, F3)
    e = abs(np.log(F1/tgt[0])) + abs(np.log(F2/tgt[1]))
    return e, (F1, F2, F3)

def tune(vowel, inits):
    tgt = TARGETS[vowel]
    best = (9.9, None, None)
    for init in inits:
        p = np.array(init, dtype=float)
        e, F = err(p, tgt)
        # random search
        for it in range(900):
            q = p + rng.normal(0, [1.2, 3.0, 1.2, 0.35, 1.2, 0.7])
            q[0] = np.clip(q[0], 1.0, 9.0); q[1] = np.clip(q[1], 3, 40)
            q[2] = np.clip(q[2], 1.5, 12); q[3] = np.clip(q[3], 0.15, 4.0)
            q[4] = np.clip(q[4], 0.5, 9.0); q[5] = np.clip(q[5], 0.15, 7.0)
            e2, F2 = err(q, tgt)
            if e2 < e:
                p, e, F = q, e2, F2
        # coordinate descent
        steps = np.array([0.6, 1.5, 0.6, 0.18, 0.6, 0.35])
        for rounds in range(120):
            improved = False
            for j in range(6):
                for s in (1, -1):
                    q = p.copy(); q[j] += s * steps[j]
                    q[0] = np.clip(q[0], 1.0, 9.0); q[1] = np.clip(q[1], 3, 40)
                    q[2] = np.clip(q[2], 1.5, 12); q[3] = np.clip(q[3], 0.15, 4.0)
                    q[4] = np.clip(q[4], 0.5, 9.0); q[5] = np.clip(q[5], 0.15, 7.0)
                    e2, F2 = err(q, tgt)
                    if e2 < e - 1e-4:
                        p, e, F = q, e2, F2; improved = True
            if not improved:
                steps *= 0.55
                if steps.max() < 0.01: break
        if e < best[0]:
            best = (e, p.copy(), F)
        print(vowel, "init done err", round(e,3), "F", F, "p", np.round(p,2))
    return best

INITS = {
 "a": [[3.0, 10, 5, 1.2, 5.0, 5.0], [2.0, 8, 4, 0.8, 6.0, 6.0], [4.0, 14, 6, 1.5, 4.0, 4.0]],
 "i": [[6.0, 33, 4, 0.35, 3.0, 2.5], [7.0, 30, 5, 0.5, 4.0, 3.0], [5.0, 36, 3, 0.3, 2.0, 2.0]],
 "u": [[6.0, 24, 5, 0.8, 3.0, 0.4], [5.0, 20, 6, 1.0, 2.5, 0.3], [7.0, 27, 4, 0.6, 3.5, 0.5]],
}
out = {}
for v in ("a", "i", "u"):
    e, p, F = tune(v, INITS[v])
    out[v] = {"params": [round(float(x), 3) for x in p], "F": F, "err": round(float(e), 4)}
    print("BEST", v, out[v])
json.dump(out, open("vowels.json", "w"), indent=1)
