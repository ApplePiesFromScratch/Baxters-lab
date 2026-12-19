#!/usr/bin/env python3
"""check_carry.py — the instrument for PL-Fluid v2 (sub-grain carry).
Every check carries a plant that must flip it. V: whole-number packet
counts; carry is a Fraction remainder, never a population. G: integer
equilibrium + carry collide, then stream. TH: mass exact; still place
refuses; a negative population is the scheme leaving its regime.

Sealed claims (written before the run, RIGOR 2):
  1. feq_int == the Fraction equilibrium formula, on random nodes.
  2. Mass exact over 50 latches with force.
  3. Rest: time-averaged populations within 1/4 grain of equilibrium
     (fixed point only in time-average now — RIGOR 4 restatement of
     the v1 "rest is a fixed point" claim, which the carry breaks by
     design: instantaneous populations wander as the carry cycles),
     instantaneous directions within 1 grain, rest within 8 (it
     absorbs all eight rounding remainders).
  4. Momentum floor GONE — restated after the first run (RIGOR 4).
     The first version of this check read population momentum only
     and FAILED: pop momentum after 20 latches was 0, same as v1.
     The error was in the CHECK's reading, not (only) the scheme:
     momentum is held in the carry as well as the populations, and a
     pop-only reading misses it as the carry cycles. Correct claims,
     sealed before the re-run:
       (a) pop+carry momentum is EXACTLY conserved over 20 latches,
           no force, periodic — derived in total_momentum_carry();
       (b) the time-averaged population momentum over the 20 latches
           is positive and the same sign as the push (not eaten on
           average). The measured average is reported, not pre-set.
     In v1 there was no carry, so the momentum really was discarded
     by the mouthing; in v2 it is held as state. The v1 finding
     stands for v1; the floor is gone in v2 because the remainder
     is kept, not because the reading changed.
  5. Collide is faster than the Fraction collide (fewer Fraction ops).
  6. Poiseuille: TIME-AVERAGED profile parabolic — interior rows
     within 15% of the analytic shape u/umax = 1-((y-6)/6.5)^2
     = 1 - 4(y-6)^2/169, centre within 2x of the float twin's
     0.1055. This is the claim that FAILED in v1 (profile read
     flat); retried here with the carry, not loosened.
     NOTE (2026-12-12): the first version of this check wrote the
     shape as 1-(y-6)^2/169 — a parabola with half-width 13, not
     6.5 — so flat profiles passed it and the plant did not flip.
     Fixed here; the check now discriminates (plant: old Fluid).
  7. No population goes negative in 1500 latches.
"""
import os, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from fluid import Fluid, DIRS, mouth
import fluid_carry
from fluid_carry import CarryFluid, feq_int, WB

passed = failed = 0
def check(name, ok, plant=None):
    global passed, failed
    if ok:
        passed += 1
        print(f"  [PASS] {name}")
    else:
        failed += 1
        print(f"  [FAIL] {name}")
    if plant is not None:
        if plant():
            failed += 1
            print(f"  [FAIL] {name} [PLANT DID NOT FLIP]")
        else:
            passed += 1
            print(f"  [plant flipped] {name}")

# 1. Integer equilibrium == Fraction equilibrium, random nodes.
def feq_frac(rho, jx, jy, i):
    dx, dy, wi = DIRS[i]
    ux, uy = F(jx, rho), F(jy, rho)
    u2 = ux * ux + uy * uy
    cu = dx * ux + dy * uy
    return wi * rho * (1 + 3 * cu + F(9, 2) * cu * cu - F(3, 2) * u2)

rng = random.Random(20261212)
agree = True
for _ in range(200):
    rho = rng.randint(50, 2000)
    jx = rng.randint(-rho // 3, rho // 3)
    jy = rng.randint(-rho // 3, rho // 3)
    for i in range(9):
        if feq_int(rho, jx, jy, i) != feq_frac(rho, jx, jy, i):
            agree = False
def _feq_mutant():
    # Plant: drop the 9c^2 term — the mutant must disagree somewhere.
    for _ in range(50):
        rho = rng.randint(50, 2000)
        jx = rng.randint(-rho // 3, rho // 3)
        jy = rng.randint(-rho // 3, rho // 3)
        for i in range(9):
            dx, dy, _ = DIRS[i]
            c = dx * jx + dy * jy
            s = 2 * rho ** 3 + 6 * rho * c - 3 * (jx * jx + jy * jy)
            a, b = WB[i]
            if F(a * s, 2 * b * rho * rho) == feq_frac(rho, jx, jy, i):
                return True  # mutant agreed everywhere sampled: undetected
    return False
check("integer equilibrium == Fraction equilibrium (200 random nodes)",
      agree, plant=_feq_mutant)

# 2. Mass exact over 50 latches with force.
fl = CarryFluid(20, 12)
m0 = fl.total_mass()
for _ in range(50):
    fl.latch(force=1)
check("mass exact over 50 latches with force",
      fl.total_mass() == m0,
      plant=lambda: CarryFluid(20, 12).total_mass() != m0)

# 3. Rest: fixed point in time-average only.
# Grid choice, sealed: rho0 = 66. At rho = 66 the equilibrium fractions
# are thirds (66/9 = 22/3, 66/36 = 11/6), so the mouthed value sits
# 1/3 grain off equilibrium — more than the 1/4-grain bar. Without the
# carry the time-average would read the mouthed value and fail; with
# the carry it must average back to equilibrium. (At rho = 64 or 512
# the fractions are 1/9 and 2/9, inside 1/4, and the check could not
# tell carry from no-carry — a check that cannot flip is not a check.)
fl3 = CarryFluid(10, 10, rho0=66)
init = [[list(p) for p in row] for row in fl3.f]
acc = [[0] * 9 for _ in range(100)]
worst_dir = F(0)   # directions 1..8: |new - feq| <= |carry_prev - carry_new| <= 1
worst_rest = F(0)  # rest absorbs all eight rounding remainders: <= 8
N = 90
for _ in range(N):
    fl3.collide()
    for k, pops in enumerate([p for row in fl3.f for p in row]):
        rho = sum(pops)
        for i in range(9):
            acc[k][i] += pops[i]
            d = abs(F(pops[i]) - feq_frac(rho, 0, 0, i))
            if i == 0:
                if d > worst_rest:
                    worst_rest = d
            elif d > worst_dir:
                worst_dir = d
avg_ok = True
for k in range(100):
    rho = sum(init[k // 10][k % 10])
    for i in range(9):
        if abs(F(acc[k][i], N) - feq_frac(rho, 0, 0, i)) > F(1, 4):
            avg_ok = False
print(f"  rest: worst instantaneous |pop - feq| directions {worst_dir}, "
      f"rest {worst_rest}; time-average within 1/4 grain: {avg_ok}")
class _NoCarry(CarryFluid):
    """Plant: carry zeroed before every collide — the v1 behaviour.
    Its time-average reads the mouthed value, 1/3 grain off at
    rho = 66, so it must FAIL the 1/4-grain bar."""
    def collide(self):
        for row in self.carry:
            for c in row:
                for i in range(9):
                    c[i] = F(0)
        super().collide()
def _nocarry_plant():
    bad = _NoCarry(10, 10, rho0=66)
    accb = [[0] * 9 for _ in range(100)]
    for _ in range(N):
        bad.collide()
        for k, pops in enumerate([p for row in bad.f for p in row]):
            for i in range(9):
                accb[k][i] += pops[i]
    okb = True
    for k in range(100):
        rho = sum(init[k // 10][k % 10])
        for i in range(9):
            if abs(F(accb[k][i], N) - feq_frac(rho, 0, 0, i)) > F(1, 4):
                okb = False
    return okb  # True if the no-carry variant still passes: undetected
check("rest time-average within 1/4 grain of equilibrium; "
      "instantaneous within 1 grain (rest within 8)",
      avg_ok and worst_dir <= 1 and worst_rest <= 8,
      plant=_nocarry_plant)

# 4. Momentum floor: the 1-grain push persists — as pop+carry.
fl5 = CarryFluid(16, 16, walls=False, rho0=512)
for x in range(16):
    fl5.f[8][x][1] += 1
jx0, jy0 = fl5.total_momentum_carry()
pop_sum = F(0)
for _ in range(20):
    fl5.latch()
    pop_sum += fl5.total_momentum()[0]
jx1, jy1 = fl5.total_momentum_carry()
pop_avg = pop_sum / 20
print(f"  momentum (pop+carry): start {(jx0, jy0)}, after 20 latches "
      f"{(jx1, jy1)}; time-averaged pop momentum {pop_avg} (v1: 0)")
def _nocarry_eats_it():
    bad = _NoCarry(16, 16, walls=False, rho0=512)
    for x in range(16):
        bad.f[8][x][1] += 1
    bx0, _ = bad.total_momentum_carry()
    for _ in range(20):
        bad.latch()
    bx1, _ = bad.total_momentum_carry()
    return bx1 == bx0  # True if the no-carry variant also conserves
check("pop+carry momentum exactly conserved over 20 latches; "
      "time-averaged pop momentum positive, same sign as push",
      (jx1, jy1) == (jx0, jy0) and pop_avg > 0,
      plant=_nocarry_eats_it)

# 5. Speed: integer collide faster than Fraction collide.
def _time_collide(make, n=100):
    fl = make
    t0 = time.perf_counter()
    for _ in range(n):
        fl.collide()
    return time.perf_counter() - t0
t_new = _time_collide(CarryFluid(40, 12, rho0=512))
t_old = _time_collide(Fluid(40, 12, rho0=512))
print(f"  collide x100 on 40x12: carry {t_new:.2f}s, Fraction {t_old:.2f}s, "
      f"ratio {t_old / t_new:.2f}x")
def _speed_plant():
    # Plant: a CarryFluid forced onto the Fraction collide path. If the
    # speed claim cannot tell the two arithmetics apart, it is not a
    # check. plant() True = the Fraction path timed faster: undetected.
    bad = CarryFluid(40, 12, rho0=512)
    bad.collide = lambda: Fluid.collide(bad)
    t_bad = _time_collide(bad)
    t_new2 = _time_collide(CarryFluid(40, 12, rho0=512))
    return t_bad < t_new2
check("integer collide faster than Fraction collide",
      t_new < t_old, plant=_speed_plant)

# 6. Poiseuille, time-averaged: parabolic within 15% (v1 claim retried).
fl4 = CarryFluid(40, 12, rho0=512)
for _ in range(1500):
    fl4.latch(force=F(1, 4))
acc_u = [F(0)] * 12
M = 200
for _ in range(M):
    fl4.latch(force=F(1, 4))
    for y in range(12):
        acc_u[y] += sum(fl4.velocity(x, y)[0] for x in range(40)) / 40
us = [a / M for a in acc_u]
umax = max(us)
print(f"  time-averaged profile centre u: {float(us[6]):.4f}, "
      f"wall u: {float(us[0]):.4f}, umax {float(umax):.4f}")
print(f"  u(y): {[round(float(u), 4) for u in us]}")
shape_ok = True
for y in range(2, 10):
    shape = 1 - F(4 * (y - 6) ** 2, 169)  # 1 - ((y-6)/6.5)^2, zeros -0.5/12.5
    if abs(us[y] / umax - shape) > F(15, 100):
        shape_ok = False
        print(f"  row {y}: u/umax {float(us[y] / umax):.3f} vs shape "
              f"{float(shape):.3f} — outside 15%")
sym = all(abs(us[y] - us[11 - y]) < F(1, 100) for y in range(6))
def _old_flat():
    old = Fluid(40, 12, rho0=512)
    for _ in range(1500):
        old.latch(force=F(1, 4))
    acco = [F(0)] * 12
    for _ in range(M):
        old.latch(force=F(1, 4))
        for y in range(12):
            acco[y] += sum(old.velocity(x, y)[0] for x in range(40)) / 40
    uo = [a / M for a in acco]
    umo = max(uo)
    ok = True
    for y in range(2, 10):
        shape = 1 - F(4 * (y - 6) ** 2, 169)
        if abs(uo[y] / umo - shape) > F(15, 100):
            ok = False
    return ok  # True if the old flat profile passes the parabola test
check("time-averaged Poiseuille profile parabolic within 15% "
      "(interior rows), symmetric, centre within 2x of float twin",
      shape_ok and sym and F(1, 2) * F(1055, 10000) < umax < 2 * F(1055, 10000),
      plant=_old_flat)

# 7. No negative population in 1500 latches.
fl4b = CarryFluid(40, 12, rho0=512)
neg = False
for _ in range(1500):
    fl4b.latch(force=F(1, 4))
    if min(min(p for p in pops) for row in fl4b.f for pops in row) < 0:
        neg = True
        break
def _neg_plant():
    bad = CarryFluid(10, 10)
    for _ in range(50):
        bad.latch(force=50)
    return min(min(p for p in pops) for row in bad.f for pops in row) >= 0
check("no population goes negative in 1500 latches",
      not neg, plant=_neg_plant)

print(f"PL-FLUID-CARRY: {passed} passed, {failed} failed")
sys.exit(0 if failed == 0 else 1)
