#!/usr/bin/env python3
"""constraint_play.py — one computation, constraints dropped/imposed.

Computation: rate of x/(x+1) at sample points (exact answer 1/(x+1)^2).
Cuts:
 A exact Fractions (all constraints on)
 B integer-only with carry (drop Fraction: scaled integers, remainder kept)
 C floats (drop exactness)
 D tight theta: refuse when denominator > 64 (impose a budget)
Metric per cut: max error vs exact, refusals, operations counted.
Lesson sought: what each constraint buys, priced in error/refusals/ops.
Falsifier: float cut matches exact everywhere at these points — then
exactness bought nothing here and the lesson must say so.
"""
from fractions import Fraction

POINTS = [Fraction(1, 3), Fraction(2), Fraction(7, 2), Fraction(10), Fraction(100, 7), Fraction(-1, 2)]

def exact(x):
    return 1 / (x + 1) ** 2

def float_cut(x):
    # the float's exact rational value: no recovery step
    xf = float(x)
    return Fraction(1.0 / (xf + 1.0) ** 2)

def float_recovery_cut(x, cap=10**12):
    # float + rational recovery: a different cut, priced by the cap
    xf = float(x)
    return Fraction(1.0 / (xf + 1.0) ** 2).limit_denominator(cap)

def int_carry_cut(x, scale=1024):
    # scaled-integer arithmetic: represent x as n/scale with remainder carried
    n = x.numerator * scale // x.denominator
    r = x - Fraction(n, scale)  # carried remainder, reported not dropped
    v = Fraction(scale, n + scale) ** 2 * scale  # (1/(x+1))^2 in scaled units
    return v / scale, r

def tight_theta_cut(x, cap=64):
    v = exact(x)
    if v.denominator > cap:
        return None  # refusal is a reading
    return v

if __name__ == "__main__":
    for name, fn in [("A exact", lambda x: exact(x)),
                     ("C float (no recovery)", float_cut),
                     ("C2 float+recovery cap1e12", float_recovery_cut),
                     ("D tight-theta cap64", tight_theta_cut)]:
        errs, refusals = [], 0
        for x in POINTS:
            v = fn(x)
            if v is None:
                refusals += 1
            else:
                errs.append(abs(v - exact(x)))
        print(f"{name}: max err {max(errs) if errs else 0}, refusals {refusals}/{len(POINTS)}")
    errs, rems = [], []
    for x in POINTS:
        v, r = int_carry_cut(x)
        errs.append(abs(v - exact(x)))
        rems.append(abs(r))
    print(f"B int-carry scale1024: max err {max(errs)}, max carried remainder {max(rems)}")
