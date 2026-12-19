#!/usr/bin/env python3
"""ScriptClock check: sealed bars B1/B2/B3 from SEAL.md, run on dataset.json."""
import json, random, subprocess, sys, os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(HERE, "dataset.json")))
FEATS = ["baxter_chars", "theta_chars", "turns", "sentences"]

def solve(A, b):
    n = len(b); M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        if M[p][c] == 0: return None
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]; M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]

def fit(train, feats):
    X = [[F(r[f]) for f in feats] for r in train]; y = [F(str(r["actual_seconds"])) for r in train]
    k = len(feats)
    A = [[sum(X[i][a] * X[i][b] for i in range(len(X))) for b in range(k)] for a in range(k)]
    bb = [sum(X[i][a] * y[i] for i in range(len(X))) for a in range(k)]
    return solve(A, bb)

def loo(feats, data):
    apes = []
    for i in range(len(data)):
        c = fit([r for j, r in enumerate(data) if j != i], feats)
        p = float(sum(cc * F(data[i][f]) for cc, f in zip(c, feats)))
        apes.append(abs(p - data[i]["actual_seconds"]) / data[i]["actual_seconds"] * 100)
    return apes

def naive_loo(data):
    apes = []
    for i in range(len(data)):
        tr = [r for j, r in enumerate(data) if j != i]
        wpm = sum(r["words"] for r in tr) / sum(r["actual_seconds"] for r in tr) * 60
        p = data[i]["words"] / wpm * 60
        apes.append(abs(p - data[i]["actual_seconds"]) / data[i]["actual_seconds"] * 100)
    return apes

def med(v):
    s = sorted(v); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2

ok = True
na = naive_loo(rows); ma = loo(FEATS, rows)
rel = (med(na) - med(ma)) / med(na) * 100
print(f"B1: naive median APE {med(na):.3f}%  model {med(ma):.3f}%  relative improvement {rel:.1f}% (bar >=30%)")
ok &= rel >= 30
w10 = sum(1 for a in ma if a <= 10)
print(f"B2: within +-10%: {w10}/{len(rows)} = {w10/len(rows)*100:.1f}% (bar >=90%)")
ok &= w10 / len(rows) >= 0.9
random.seed(7)
sh = [dict(r) for r in rows]; secs = [r["actual_seconds"] for r in sh]; random.shuffle(secs)
for r, s in zip(sh, secs): r["actual_seconds"] = s
sa = loo(FEATS, sh)
print(f"B3a plant shuffle: model median APE {med(sa):.2f}% (fit destroyed if >> {med(ma):.2f}%)")
ok &= med(sa) > 5 * med(ma)
a2 = loo(["baxter_chars", "theta_chars", "sentences"], rows)
print(f"B3b plant drop-turns: {med(a2):.3f}% vs full {med(ma):.3f}% (delta {med(a2)-med(ma):+.3f} — priced, term kept if delta>0)")
ok &= med(a2) > med(ma)
# CLI smoke: ledger_ep2 must THETA at 15-min band; metra_ep1 must PASS
r1 = subprocess.run([sys.executable, os.path.join(HERE, "scriptclock.py"), "check",
                     os.path.expanduser("~/workspace/Baxters-lab/podcast/ledger_ep2_script.txt")],
                    capture_output=True, text=True)
print("CLI ledger_ep2 rc", r1.returncode, "(expect 2)"); ok &= r1.returncode == 2
r2 = subprocess.run([sys.executable, os.path.join(HERE, "scriptclock.py"), "check",
                     os.path.expanduser("~/workspace/Baxters-lab/podcast/metra_ep1_script.txt")],
                    capture_output=True, text=True)
print("CLI metra_ep1 rc", r2.returncode, "(expect 0)"); ok &= r2.returncode == 0
print("SCRIPTCLOCK CHECK", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
