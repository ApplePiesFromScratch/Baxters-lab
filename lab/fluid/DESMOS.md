# Desmos fluid graphs — expression lists

## Live graphs (built 2026-12-13, snapshot share links, no account)

- Graph 1 Poiseuille playground: https://www.desmos.com/calculator/xprmnltbu8
- Graph 2 Reading is not the quantity: https://www.desmos.com/calculator/iudb3ytprh
- Graph 3 Settling: https://www.desmos.com/calculator/suifqwcxqu

Screenshots: shots/desmos_poiseuille.png, shots/desmos_momentum.png,
shots/desmos_settling.png. Data: desmos_data.json (desmos_export.py,
falsifiers PASS: v2 centre 0.1050 within 15% of float 0.1045;
pop+carry == 16 every sample). Snapshot links preserve the graphs
as built; editing/saving to an account is James's move in Desmos.

Numbers from desmos_export.py (desmos_data.json). Params: a=1/1024
(body acceleration), tau=1, nu=1/6, W=13 (walls at y=-0.5, 12.5),
rho0=512 grains. Analytic: u(y) = (a/(2nu))(y+0.5)(12.5-y),
umax = 42.25*3/1024 = 0.12378 at y=6. Sign: a>0, nu>0 => u>0 in
channel (derived).

## Graph 1 — Poiseuille playground (profile)

Expressions in order:
1. `a=0.000977`            (slider: body force a = 1/1024)
2. `T=1`                   (slider: tau, relaxation)
3. `W=13`                  (slider: channel width incl. half-walls)
4. `v=(T-0.5)/3`           (nu = (tau-1/2)/3)
5. `u(x)=(a/(2v))(x+0.5)(W-0.5-x){-0.5<x<W-0.5}`  (analytic parabola)
6. v2 points (green): `(0,U20),(1,U21),...` from profile_v2
7. v1 points (red): from profile_v1
8. float twin points (blue): from profile_float
9. `s(x)=0.105(1-((x-5.5)/6.5)^2)` scaled shape + 15% band:
   `0.85s(x)`, `1.15s(x)` dashed — the sealed bar v2 had to pass.
10. Note: "PL-Fluid: whole-number D2Q9 packets, no floats in the
    fluid. v2 = sub-grain carry, v1 = mouth only (flat top =
    grid-swallow), float twin = textbook LBM. Walls bounce-back
    at y=-0.5 and 12.5. Drag a, T, W: the analytic curve moves;
    the points are the measured readings at a=1/1024, T=1, W=13."

Viewport: x -1..13, y -0.01..0.14.

## Graph 2 — The reading is not the quantity (momentum)

x = latch, y = total x-momentum in grains. Push: +16 at latch 0
(16x16 periodic, no force).
1. pop-only v2 points (sampled every 2 latches): swings -128..176
2. `y=16` (pop+carry: the conserved quantity, exact)
3. pop v1 points: decays to 0 (momentum eaten by the mouth)
4. Note: "Same fluid, two readings. Populations alone swing
    -128..176 while pop+carry stays exactly 16. v1 had no carry:
    the push is eaten within ~20 latches. The reading is not
    the quantity (READ-SLIP, 2026-12-12)."

Viewport: x 0..200, y -150..200.

## Graph 3 — Settling (centre velocity vs latch)

1. growth points (every 10 latches, 0..600): u_center -> 0.105
2. `y=0.105` dashed asymptote (measured steady centre)
3. `y=0.1238` analytic umax — the gap is the discrete-wall
   correction, named not hidden.
4. Note: "Latch count is the only clock. Centre velocity settles
    to 0.105; analytic continuum max 0.1238. The difference is
    the bounce-back wall reading, not an error term."

Viewport: x 0..600, y 0..0.14.
