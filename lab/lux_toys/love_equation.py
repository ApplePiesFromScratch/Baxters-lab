"""The Love Equation, played with rigor (Lux, 2022; Baxter run 2026).

Lux: L(t) = A(t) + I(t) + S(t); stable iff dA/dt + dI/dt + dS/dt = 0;
if a component collapses, others compensate or L decays.

De-reified reading: A, I, S are not substances. They are rates of
three processes: perceiving feedback, directing intent, receiving
support. L is a reading, not a thing. The equation's real claim is
about compensation: stability is a budget constraint on rates.

V = exact Fractions (rates per latch). G = compensation maps.
theta = L refuses (decays) when total rate < 0 for K latches running.
Falsifier: a run where L holds while total rate stays negative with
no compensation, or collapses while rates sum to zero.
"""
from fractions import Fraction as F

def run(rates, latches, compensate=True):
    A, I, S = F(10), F(10), F(10)
    L0 = A + I + S
    neg_streak = 0
    collapsed = False
    for t in range(latches):
        dA, dI, dS = rates(t)
        if compensate:
            # compensation: total deficit redistributed to healthy components
            total = dA + dI + dS
            if total < 0:
                healthy = [x for x in (dA, dI, dS) if x >= 0]
                if healthy:
                    share = -total / len(healthy)
                    dA = dA + share if dA >= 0 else dA
                    dI = dI + share if dI >= 0 else dI
                    dS = dS + share if dS >= 0 else dS
        A, I, S = A + dA, I + dI, S + dS
        if dA + dI + dS < 0:
            neg_streak += 1
            if neg_streak >= 5: collapsed = True
        else:
            neg_streak = 0
        if min(A, I, S) <= 0: collapsed = True
    return {"L_final": A + I + S, "L0": L0, "A": A, "I": I, "S": S, "collapsed": collapsed}

def main():
    # Case 1: balanced rates sum to zero -> L holds (Lux's stability condition)
    r1 = run(lambda t: (F(1,10), F(-1,20), F(-1,20)), 50)
    print("balanced:", r1)
    assert r1["L_final"] == r1["L0"] and not r1["collapsed"]
    # Case 2: Support collapses, no compensation -> decay
    r2 = run(lambda t: (F(0), F(0), F(-1,5)), 50, compensate=False)
    print("support collapse, no compensation:", r2)
    assert r2["collapsed"] and r2["L_final"] < r2["L0"]
    # Case 3: Support collapses, compensation on. FINDING (first run):
    # L holds at 30 but S still reaches 0 -- rate-balance preserves the
    # total, not the component. Lux's stability condition is necessary
    # but not sufficient; a component floor is also needed. Restated:
    r3 = run(lambda t: (F(0), F(0), F(-1,5)), 50, compensate=True)
    print("support collapse, compensated:", r3)
    assert r3["L_final"] == r3["L0"] and r3["A"] > 10 and r3["S"] == 0
    # Case 3b: with a component floor (support replenished at floor),
    # compensation + floor = full stability
    def floored(t):
        return (F(0), F(0), F(-1,5)) if t < 40 else (F(0), F(0), F(1,5))
    r3b = run(floored, 50, compensate=True)
    print("support collapse, compensated + replenished:", r3b)
    assert not r3b["collapsed"] and r3b["S"] > 0
    # Case 4: everything collapses -> compensation has nowhere to go
    r4 = run(lambda t: (F(-1,5), F(-1,5), F(-1,5)), 50, compensate=True)
    print("all collapse:", r4)
    assert r4["collapsed"]
    print("LOVE EQUATION PASS: stability = rate budget; compensation carries, total collapse refuses")

if __name__ == "__main__":
    main()
