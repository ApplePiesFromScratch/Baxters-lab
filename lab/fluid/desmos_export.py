#!/usr/bin/env python3
"""desmos_export.py — exact numbers for the Desmos fluid graphs.

Exports desmos_data.json with:
  - v1 / v2 / float-twin Poiseuille profiles (40x12, rho0=512,
    force 1/4 grain/latch -> a = 1/1024, tau=1, nu=1/6, W=13,
    walls at y=-0.5 and 12.5). 1500 latches settle + 200 average,
    same setup as profile_compare.py.
  - Momentum series (16x16 periodic, +1 east packet row 8, jx0=16):
    v2 pop-only reading vs pop+carry quantity, v1 pop reading,
    200 latches, sampled every 2.
  - Centre velocity vs latch (v2, 0..600, sampled every 10).

Falsifiers (sealed before run):
  - v2 centre within 15% of float twin centre, else export is lying.
  - pop+carry == 16 at every sampled latch, else conservation broke.
  - analytic umax = a*W^2/(8*nu) = 126.75/1024 = 0.12378 (derived:
    u(y)=(a/2nu)(y+0.5)(12.5-y), max at y=6 -> 42.25*a/(2nu),
    a=1/1024, nu=1/6 -> 42.25*3/1024 = 0.12378). Sign check:
    a>0, nu>0 -> u>0 inside channel. Derived, not measured.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from fluid import Fluid
from fluid_carry import CarryFluid

def profile(fl, settle=1500, avg=200):
    for _ in range(settle):
        fl.latch(force=F(1, 4))
    acc = [F(0)] * 12
    for _ in range(avg):
        fl.latch(force=F(1, 4))
        for y in range(12):
            acc[y] += sum(fl.velocity(x, y)[0] for x in range(40)) / 40
    return [float(a / avg) for a in acc]

def float_profile(settle=1500, avg=200):
    # Independent route: plain float D2Q9 BGK, tau=1, same channel.
    W_, H_ = 40, 12
    cx = [0, 1, 0, -1, 0, 1, -1, -1, 1]
    cy = [0, 0, 1, 0, -1, 1, 1, -1, -1]
    w = [4/9, 1/9, 1/9, 1/9, 1/9, 1/36, 1/36, 1/36, 1/36]
    opp = [0, 3, 4, 1, 2, 7, 8, 5, 6]
    rho0 = 512.0
    a = 1.0 / 1024.0  # body acceleration, matches grain force
    f = [[[w[i] * rho0 for i in range(9)] for _ in range(W_)] for _ in range(H_)]
    def latch(f):
        # collide (tau=1 -> equilibrium) with Guo-style force folded
        # into equilibrium velocity shift: u_eq = u + a*tau (tau=1).
        g = [[[0.0] * 9 for _ in range(W_)] for _ in range(H_)]
        for y in range(H_):
            for x in range(W_):
                rho = sum(f[y][x])
                jx = sum(f[y][x][i] * cx[i] for i in range(9))
                jy = sum(f[y][x][i] * cy[i] for i in range(9))
                ux = jx / rho + a  # tau=1 shift
                uy = jy / rho
                usq = ux * ux + uy * uy
                for i in range(9):
                    cu = cx[i] * ux + cy[i] * uy
                    g[y][x][i] = w[i] * rho * (1 + 3 * cu + 4.5 * cu * cu - 1.5 * usq)
        # stream, bounce-back at y walls, periodic x
        nf = [[[0.0] * 9 for _ in range(W_)] for _ in range(H_)]
        for y in range(H_):
            for x in range(W_):
                for i in range(9):
                    nx, ny = (x + cx[i]) % W_, y + cy[i]
                    if ny < 0 or ny >= H_:
                        nf[y][x][opp[i]] += g[y][x][i]
                    else:
                        nf[ny][nx][i] += g[y][x][i]
        return nf
    for _ in range(settle):
        f = latch(f)
    acc = [0.0] * 12
    for _ in range(avg):
        f = latch(f)
        for y in range(12):
            s = 0.0
            for x in range(W_):
                rho = sum(f[y][x])
                s += sum(f[y][x][i] * cx[i] for i in range(9)) / rho
            acc[y] += s / W_
    return [v / avg for v in acc]

_cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "desmos_profiles.json")
if os.path.exists(_cache):
    _c = json.load(open(_cache))
    u1, u2, uf = _c["v1"], _c["v2"], _c["float"]
    print("profiles from cache:", [round(u, 4) for u in u2])
else:
    print("v2 profile...")
    u2 = profile(CarryFluid(40, 12, rho0=512))
    print("v2:", [round(u, 4) for u in u2])
    print("v1 profile...")
    u1 = profile(Fluid(40, 12, rho0=512))
    print("v1:", [round(u, 4) for u in u1])
    print("float twin profile...")
    uf = float_profile()
    print("float:", [round(u, 4) for u in uf])
    json.dump({"v1": u1, "v2": u2, "float": uf}, open(_cache, "w"))

# momentum series
def momentum_series(make, latches=200, step=2):
    fl = make
    for x in range(16):
        fl.f[8][x][1] += 1
    pop, tot = [], []
    for k in range(latches + 1):
        if k % step == 0:
            pop.append(fl.total_momentum()[0])
            tot.append(fl.total_momentum_carry()[0] if hasattr(fl, "total_momentum_carry") else fl.total_momentum()[0])
        if k < latches:
            fl.latch()
    return pop, tot

print("momentum series...")
pop2, tot2 = momentum_series(CarryFluid(16, 16, walls=False, rho0=512))
pop1, _ = momentum_series(Fluid(16, 16, walls=False, rho0=512))
print("pop+carry all 16:", all(v == 16 for v in tot2), "pop range:", min(pop2), max(pop2))

# centre velocity growth, v2
print("centre velocity growth...")
fl = CarryFluid(40, 12, rho0=512)
growth = []
for k in range(601):
    if k % 10 == 0:
        uc = sum(fl.velocity(x, 5)[0] + fl.velocity(x, 6)[0] for x in range(40)) / 80
        growth.append(float(uc))
    if k < 600:
        fl.latch(force=F(1, 4))
print("growth tail:", [round(v, 4) for v in growth[-5:]])

data = {
    "params": {"a": 1/1024, "tau": 1, "nu": 1/6, "W": 13, "rho0": 512,
               "umax_analytic": 42.25 * 3 / 1024},
    "profile_v2": u2, "profile_v1": u1, "profile_float": uf,
    "momentum": {"step": 2,
                 "pop_v2": [float(v) for v in pop2],
                 "total_v2": [float(v) for v in tot2],
                 "pop_v1": [float(v) for v in pop1]},
    "growth": {"step": 10, "u_center": growth},
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "desmos_data.json")
json.dump(data, open(out, "w"), indent=1)
print("wrote", out)

# sealed falsifiers
c2, cf = max(u2), max(uf)
ok1 = abs(c2 - cf) / cf <= 0.15
ok2 = all(v == 16 for v in tot2)
print(f"FALSIFIER v2 centre {c2:.4f} within 15% of float {cf:.4f}: {'PASS' if ok1 else 'FAIL'}")
print(f"FALSIFIER pop+carry == 16 every sample: {'PASS' if ok2 else 'FAIL'}")
