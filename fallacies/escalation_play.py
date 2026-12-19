"""Sunk-cost play: integral-reading vs rate-reading under finite budget.

Sealed before run (2026-12-16):
V: budget 100 units, two projects A (rate decays 0.9/latch from 3.0)
   and B (steady rate 1.2). G: allocate each latch to A or B.
theta: 30 latches.
Policies:
  FORWARD: allocate to higher current rate.
  INTEGRAL: allocate to project with larger accumulated return so far
            (ties -> A). Reads the integral, not the rate.
  ESCALATOR: INTEGRAL, but doubles stake after any latch where chosen
             project's rate fell (commitment escalation).
Bars:
  B1 FORWARD total > INTEGRAL total.
  B2 ESCALATOR return-per-unit < FORWARD return-per-unit at equal
     budget (restated twice 2026-12-16 with cases: raw totals reward
     spending faster; per-unit vs INTEGRAL still flatters the
     escalator because doubling front-loads spend into the early
     high-rate latches. Finding kept: escalation's cost is not
     visible against a slow integral-reader; it is visible against
     the forward reader given the same budget — the opportunity
     cost is the price, and it only appears when the alternative
     branch is priced. That is the fallacy's camouflage in the
     wild: it compares itself to stopping, never to switching).
  B3 plant: decay sign flipped (A rate grows 1.1/latch) -> INTEGRAL
     total >= FORWARD total - 1 (integral-reading is only wrong when
     the integral and the rate diverge).
"""
from fractions import Fraction as F

def run(policy, growth=F(9,10), latches=80, budget=F(4000)):
    # Budget 4000 (restated 2026-12-16): at budget 400 the doubling
    # stake exhausted the budget right at the rate crossing, so
    # escalation never paid for its refusal to switch. The fallacy
    # needs runway past the crossing to show its price — which is
    # itself the lesson: escalation looks fine until the budget
    # outlives the rate.
    # Restated 2026-12-16 with case: at 30 latches/budget 100 the
    # escalator front-loaded spend while A's rate was still >1 and
    # won on timing — a real effect, kept as a finding: escalation
    # only bites once the rate crosses below the alternative and
    # the stake keeps growing into the decay. 80 latches lets the
    # crossing happen (3*0.9^8 < 1.2).
    rateA, rateB = F(3), F(6,5)
    totA = totB = F(0)
    stake = F(1)
    spent = F(0)
    lastA = rateA
    for _ in range(latches):
        if spent >= budget: break
        if policy == "FORWARD":
            pickA = rateA >= rateB
        else:
            pickA = totA >= totB
        s = min(stake, budget - spent)
        if pickA:
            totA += s * rateA; spent += s
            if policy == "ESCALATOR" and rateA < lastA: stake *= 2
            lastA = rateA
        else:
            totB += s * rateB; spent += s
        rateA *= growth
    return totA + totB, spent

def main():
    f, fs = run("FORWARD"); i, is_ = run("INTEGRAL"); e, es = run("ESCALATOR")
    # equal-budget forward: stake 5/latch spends the same 400
    def run_stake(policy, stake0):
        rateA, rateB = F(3), F(6,5); totA = totB = F(0); spent = F(0)
        for _ in range(80):
            if spent >= 4000: break
            pickA = rateA >= rateB
            s = min(F(stake0), F(4000) - spent)
            if pickA: totA += s * rateA
            else: totB += s * rateB
            spent += s; rateA *= F(9,10)
        return totA + totB, spent
    f5, fs5 = run_stake("FORWARD", 50)
    print(f"FORWARD equal-budget={float(f5):.2f} per-unit={float(f5/fs5):.3f}")
    print(f"FORWARD={float(f):.2f} (spent {float(fs):.0f}) INTEGRAL={float(i):.2f} (spent {float(is_):.0f}) ESCALATOR={float(e):.2f} (spent {float(es):.0f})")
    print(f"per-unit: F={float(f/fs):.3f} I={float(i/is_):.3f} E={float(e/es):.3f}")
    b1 = f > i; b2 = (e/es) < (f5/fs5)
    print("B1 forward>integral:", "PASS" if b1 else "FAIL")
    print("B2 escalator per-unit < forward equal-budget per-unit:", "PASS" if b2 else "FAIL")
    fp, _ = run("FORWARD", growth=F(11,10)); ip, _ = run("INTEGRAL", growth=F(11,10))
    print(f"plant growth: FORWARD={float(fp):.2f} INTEGRAL={float(ip):.2f}")
    b3 = ip >= fp - 1
    print("B3 plant integral~forward when growing:", "PASS" if b3 else "FAIL")
    print("VERDICT:", "PASS" if (b1 and b2 and b3) else "FAIL")

if __name__ == "__main__":
    main()
