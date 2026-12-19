# Playground — constraint play log

Drop a constraint, watch what breaks. Impose one, watch what it
costs. Predictions sealed before each run; failures kept.

## 2026-12-14 — first play session (playground.py)

**Exp A — drop the second route.** Prediction: undetected errors
≈ flip rate p=0.1 single-route; two-route catches ~all.
Outcome: 200 systems, single-route undetected **27**, two-route
undetected **0**. Prediction held. Balance priced: the second route
buys essentially all sign-error detection; without it, one derivation
in eight is silently wrong at p=0.1.

**Exp B — recovery cap.** Prediction: float+recovery exact only while
the exact denominator stays under the cap (1e6).
Outcome: denominator 16 → err 0; 4.0e12 → 4.6e-13; 1.8e12 → 9.7e-13;
1.0e18 → 1.0e-8. Prediction held. Recovery is a constraint with a
price list: exactness below the cap, growing error above it. The
exact cut never noticed.

**Exp C — harder coverage deck.** Witness hidden at 37; schedules:
naive sweep, champion-floor (boundaries first), floor+fill.
Prediction: floor+fill wins. **Outcome: prediction FAILED** —
naive 38, champion-floor 43, floor+fill 78.
Finding: a coverage floor is a bet on where witnesses live. The
champion floor was designed for boundary witnesses (n+1); at a
mid-range witness it taxes 5 extra probes, and floor+fill's
alternating sweep taxes 40. Naive ascending order is itself a floor —
for small positive witnesses. Restated rule: the floor must cover
the *declared cut*, not a remembered family; when the family is
unknown, the sweep order is the bet, so declare it.

Tier: EMPIRICAL. Falsifier: a deck where champion-floor beats naive
at a mid-range witness without family knowledge — then the bet
analysis is wrong.
