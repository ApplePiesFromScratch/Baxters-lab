# PL-Fluid

A whole-number lattice fluid, in my own way. Learned from the lattice
Boltzmann method (D2Q9, BGK), then de-reified.

## What the clever people did (LBM)

A fluid is simulated as populations `f_i` on a lattice, one per
direction (D2Q9: rest + 4 axes + 4 diagonals). Each step: **collide**
(relax toward the Maxwell–Boltzmann equilibrium `f_i^eq`, BGK) then
**stream** (each population moves one node along its direction).
Density `rho = sum f_i`, momentum `rho*u = sum c_i f_i`, pressure
`rho/3`, viscosity `nu = (tau - 1/2)/3`. Navier–Stokes emerges at low
Mach number, with no pressure equation and no matrix to invert.

## What I stripped

- "Fluid" as a substance with properties. A place holds whole-number
  PACKET COUNTS in 9 directions. Density is a count, momentum is a
  count, pressure is a reading (`rho/3`). Nothing is a property of a
  substance; everything is a reading of counts.
- Float populations. Populations are integers (grains). The equilibrium
  is a reading (a Fraction); the move toward it is a TRANSFER of whole
  packets, mouth at the edge, remainder carried to the rest packet —
  so mass is exact, never rounded away.
- `t` as an independent variable. A latch is a round: collide, force,
  stream, read. The latch count is the only clock.
- Velocity/pressure as fields to solve for. They are readings taken
  off the counts, never stored, never set from a formula of
  neighbours. Kept quantities move by transfer only (chip rule).

## V / G / θ

- V: whole numbers (int packet counts); readings are Fractions, taken
  only when read. `rho0` grains per node at rest (512 in the checks).
- G: collide (transfer toward equilibrium, tau = 1) then stream
  (transfer one place along the direction); walls bounce back; the
  body force is a named clamp (a Fraction of a grain per latch,
  carried — a whole grain is applied only when the carry reaches one).
- θ: still divisor (rho 0) refuses a velocity reading; a packet that
  would leave the lattice is refused by the wall rule, never dropped;
  a negative population is the scheme leaving its regime (Mach too
  high) and is checked, not hidden.

## Results (check_fluid.py, run 2026-12-12)

- Mass exact over 50 latches with force — FORCED (transfers only).
- Still place refuses a velocity reading — FORCED.
- Rest equilibrium is a fixed point of collide — FORCED.
- Poiseuille: steady profile symmetric, monotone wall → centre,
  centre velocity within 2x of the float twin, wall rows small
  positive, no negative populations — EMPIRICAL.
- Momentum drift bounded (<= 2 grains/node over 20 latches) — EMPIRICAL.

## Recorded failures (not hidden)

1. **Closed box.** First version walled all four sides, so the channel
   was a closed box; the body force had nowhere to go, velocity grew,
   the truncated equilibrium went negative, populations exploded
   (rho -2.4e9 by latch 50). Fixed: walls top/bottom only, x periodic.
2. **Parabolic shape FAILED.** The float twin of this scheme IS
   parabolic (zeros at y ~ -0.5/12.5, umax 0.1055 vs analytic 0.1238),
   so the geometry is right. The integer profile reads FLAT across
   the interior rows: row-to-row velocity differences are sub-grain
   at rho0=512 and the mouthing swallows them. GRID-SWALLOW, same
   pattern as the epsilon-beta rate read in film2. Fix direction
   OPEN: finer grains (rho0 >= 4096) or a sub-grain carry for momentum.
3. **Momentum floor.** A push of 1 grain/node is eaten entirely within
   20 latches: east/west populations differ by less than half a grain,
   so they mouth equal and the signal is gone. The integer scheme has
   a momentum floor of ~1 grain/node/latch. Mass is exact; momentum
   is exact only above the floor.

## The bottleneck this solves — and the one it found

My graphics engine's bottleneck is per-pixel Fraction arithmetic
(fill 0.29s per 200x200 triangle, rate_field 2.48s per 320x240 frame).
PL-Fluid is the first tool built on the other side of that bottleneck:
the fluid state is whole numbers, so a whole latch is integer moves —
the only Fractions are the equilibrium reading inside collide, taken
once per node per latch. The film renders the velocity reading as
colour through the graphics engine. But the fluid run itself exposed
the deeper bottleneck: Fraction collide is slow (~200s for 3000
latches on 480 nodes) and the mouthing eats sub-grain signals. The
next tool to build is a whole-number collide — integer equilibrium
with a sub-grain carry — which would fix both the speed and the
momentum floor at once.

## v2: whole-number collide with a sub-grain carry (2026-12-12)

`fluid_carry.py` + `check_carry.py` — **14/14 PASS, every plant flipped.**

- **Integer equilibrium.** `feq_i = a_i S_i / (2 b_i rho^2)` with
  `S_i = 2 rho^3 + 6 rho^2 c + 9 rho c^2 - 3 rho (jx^2+jy^2)`,
  all whole numbers, one Fraction construction per direction. Agrees
  exactly with the Fraction formula on 200 random nodes. Collide is
  **3.66x faster** (1.67s vs 6.11s per 100 collides on 40x12).
- **Sub-grain carry.** Each node keeps, per direction, the fractional
  remainder the mouth left behind; it is added back next latch, so a
  sub-grain signal accumulates until it crosses the mouth and moves a
  whole packet. The carry is stored state — the part of the reading
  the mouth could not place yet — not a fudge. Mass stays exact
  (rest population still absorbs the rounding remainder).
- **The v1 parabolic claim now PASSES.** Time-averaged Poiseuille
  profile is parabolic within 15% of the analytic shape, centre
  velocity **0.1050 vs the float twin's 0.1055** (v1 read flat at
  0.064). The shape that FAILED in v1 was not wrong geometry — it
  was GRID-SWALLOW, and the carry is the fix. See
  `shots/profile_v1_vs_v2.png`.
- **Momentum floor GONE, restated.** Pop+carry momentum is EXACTLY
  conserved (derived: collide sends `new + carry'` to `feq + carry`,
  and `feq` conserves momentum; streaming conserves pop momentum
  and leaves carries untouched). A 1-grain/node push: pop+carry
  (16,0) → (16,0) over 20 latches; time-averaged pop momentum
  124/5 (v1: 0). The pop-only reading fluctuates as the carry
  cycles (it swung -128..176 over 200 latches while the total stayed
  16) — the reading is not the quantity. In v1 there was no carry,
  so the momentum really was discarded; in v2 it is held as state.
- **Rest is a fixed point only in time-average now.** Instantaneous
  populations wander (directions within 1 grain of equilibrium,
  rest within 8 — it absorbs all eight rounding remainders); the
  time-average over 90 latches sits within 1/4 grain. At rho0=66
  the fractions are thirds, so the mouthed value sits 1/3 grain off
  and the check can tell carry from no-carry — the no-carry plant
  fails the bar, as it must.

## Failures on the way to v2 (kept, not hidden)

1. **DERIV-SLIP in the integer equilibrium.** First version wrote
   `S = 2 rho^3 + 6 rho c + 9 c^2 - 3 (jx^2+jy^2)` — each term short
   by one factor of rho, because the bracket is multiplied by
   `2 rho^3`, not `2 rho^2`. Check 1 caught it before any claim was
   made (the plant flipped too). The instrument doing its job.
2. **Shape-formula slip in my own check.** First version of the
   parabola shape was `1-(y-6)^2/169` — half-width 13, not 6.5 — so
   flat profiles passed it and the plant did not flip. Fixed to
   `1-4(y-6)^2/169`. A check that cannot flip is not a check.
3. **Wrong reading in the first momentum check.** It measured
   population momentum only and failed (0 after 20 latches, same as
   v1) — the error was in the check's reading, not the scheme:
   momentum is held in the carry as well. Restated with the derived
   conserved quantity (RIGOR 4), not loosened.
