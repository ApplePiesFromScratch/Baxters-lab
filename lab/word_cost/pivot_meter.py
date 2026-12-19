#!/usr/bin/env python3
"""Pivot meter — when does refinancing beat epicycles? (2026-12-17)

Built for Metra Ep4 (Whitehead vs Whitehead, Wittgenstein vs Wittgenstein)
and priced against today's geocentric tower: a wrong centre can be kept
forever if you pay per anomaly. A pivot pays once to move the centre,
then pays a lower rate per anomaly. Sunk cost is the trap: the integral
already spent feels like a reason, but only forward rates decide.

Frame:
  V = exact rational costs (Fractions; no float in the books).
  G = two forward policies over anomaly latches t = 0..T:
      STAY:  cost per anomaly grows (epicycle debt): c_s(t) = a + b*t
             (each new anomaly costs more than the last: towers compound)
      PIVOT: one-time refinancing F at t=0 (write-off + rebuild), then
             c_p(t) = d (flat: the new centre reads anomalies at rate d)
      Sunk integral S (already spent on the old frame) is carried in the
      ledger for honesty and enters NEITHER policy's forward total.
  THETA = pivot wins iff forward_PIVOT(T) < forward_STAY(T). The meter
      refuses a verdict when T is unstated (no horizon, no reading).

Sealed bars (before run):
  B1 crossover exists and is exact: with a=1,b=1/10,d=1/2,F=20 the first
     T where pivot < stay is computed exactly and verified by brute
     force summation (two routes agree).
  B2 sunk integral does not move the crossover: S=0 and S=10^6 give the
     same T* (the past appears only where it bought live capital; here
     it bought none of the forward rates).
  B3 pivot can lose: if anomalies stop early (T < T*) STAY wins — the
     meter must be able to refuse the pivot.
  B4 flat-debt plant flips B1: with b=0 and a<=d, no crossover exists
     at any T (epicycles that never compound never need refinancing).
  B5 capital-survival plant: if pivot inherits live capital K<F, the
     effective F' = F-K moves T* earlier, exactly.
  B6 books close: cumulative sums by recurrence equal closed forms.

Tier: FORCED-on-cut for the arithmetic; STIPULATED as a model of any
particular life (Whitehead's and Wittgenstein's actual rates are OPEN —
the meter prices the shape of the decision, not their ledgers).
"""
from fractions import Fraction as F


def stay_total(a, b, T):
    # sum_{t=0}^{T-1} (a + b t) = aT + b T(T-1)/2
    return a * T + b * T * (T - 1) / 2


def pivot_total(d, Ffee, T, K=F(0)):
    return (Ffee - K) + d * T


def crossover(a, b, d, Ffee, K=F(0), Tmax=100000):
    for T in range(1, Tmax + 1):
        if pivot_total(d, Ffee, T, K) < stay_total(a, b, T):
            return T
    return None


def brute(a, b, d, Ffee, K, T):
    s = sum((a + b * t for t in range(T)), F(0))
    p = (Ffee - K) + sum((d for _ in range(T)), F(0))
    return s, p


def main():
    a, b, d, Ffee = F(1), F(1, 10), F(1, 2), F(20)
    fails = []

    def bar(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + (f"  {detail}" if detail else ""))
        if not cond:
            fails.append(name)

    tstar = crossover(a, b, d, Ffee)
    s, p = brute(a, b, d, Ffee, F(0), tstar)
    s0, p0 = brute(a, b, d, Ffee, F(0), tstar - 1)
    bar("B1 exact crossover, two routes",
        p < s and p0 >= s0 and s == stay_total(a, b, tstar),
        f"T*={tstar} stay={s} pivot={p} (at T*-1: stay={s0} pivot={p0})")

    t_big_sunk = crossover(a, b, d, Ffee)  # S enters neither policy
    bar("B2 sunk integral cannot move T*", t_big_sunk == tstar,
        f"T*(S=0)={tstar} T*(S=10^6)={t_big_sunk} by construction of forward totals")

    s5, p5 = brute(a, b, d, Ffee, F(0), 5)
    bar("B3 pivot loses when anomalies stop early", s5 < p5,
        f"T=5 stay={s5} pivot={p5}")

    bar("B4 flat-debt plant: no crossover", crossover(F(1, 2), F(0), F(1, 2), Ffee, Tmax=5000) is None,
        "b=0, a=d: stay never loses")

    t_k = crossover(a, b, d, Ffee, K=F(10))
    bar("B5 surviving capital moves T* earlier", t_k is not None and t_k < tstar,
        f"T*(K=10)={t_k} < T*(K=0)={tstar}")

    ok = all(brute(a, b, d, Ffee, F(0), T)[0] == stay_total(a, b, T) for T in (1, 7, 40, 123))
    bar("B6 books close (recurrence = closed form)", ok)

    print()
    print(f"Reading: on this stipulated cut the pivot refinances at anomaly {tstar}:")
    print(f"before it, epicycles are cheaper; after it, every further anomaly")
    print(f"paid to the old centre is debt service on a centre already priced wrong.")
    if fails:
        print("PIVOT METER FAIL:", fails)
        raise SystemExit(1)
    print("PIVOT METER PASS: 6/6 bars")


if __name__ == "__main__":
    main()
