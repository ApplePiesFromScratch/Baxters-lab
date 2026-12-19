#!/usr/bin/env python3
"""fluid_carry.py — PL-Fluid v2: whole-number collide with a sub-grain carry.

The bottleneck PL-Fluid named for itself (2026-12-12):
  1. Fraction collide is slow (~200s / 3000 latches on 40x12).
  2. The mouthing eats sub-grain signals: a momentum of ~1 grain/node
     is gone entirely in 20 latches, and the Poiseuille profile reads
     flat across the interior rows (GRID-SWALLOW) even though the
     float twin of the same scheme IS parabolic.

The tool: a carry. Each node keeps, per direction, the fractional
remainder the mouth left behind. Next latch the remainder is added
back before mouthing, so a sub-grain signal accumulates until it
crosses the mouth and moves a whole packet. The time-average of each
population is then exactly its equilibrium reading, not the mouthed
one. Mass stays exact: the rest population still absorbs the whole
rounding remainder per node, so the mass books close every latch.

De-reified reading: the carry is not a fudge factor. It is the part
of the reading the mouth could not place yet — a remainder carried,
exactly as the chip rule carries remainders and the mouth lands once
at the edge. Nothing is rounded away; everything is placed, either
now or on a later latch.

Two changes at once, both named:
  A. Integer equilibrium. feq_i is computed in whole numbers, one
     Fraction construction per direction, instead of a chain of
     Fraction multiplications. Derivation (rho, jx, jy whole numbers;
     ux = jx/rho, uy = jy/rho; cu = (dx*jx + dy*jy)/rho; c = dx*jx+dy*jy):
       feq_i = w_i * rho * (1 + 3cu + (9/2)cu^2 - (3/2)u^2)
       2 rho^2 feq_i = w_i * (2 rho^3 + 6 rho^3 cu + 9 rho^3 cu^2
                              - 3 rho^3 u^2)
                     = w_i * S_i,  S_i = 2 rho^3 + 6 rho^2 c
                              + 9 rho c^2 - 3 rho (jx^2 + jy^2)
     with w_i = a_i/b_i, feq_i = a_i S_i / (2 b_i rho^2), all integers.
     Check against the Fraction formula on random nodes (see
     check_carry.py) — agreement of the two formulas is the plant's
     target, not identity: same frame, different arithmetic.
     NOTE (2026-12-12): the first version of this derivation wrote
     6 rho c + 9 c^2 - 3 (jx^2+jy^2) — each term short by one factor
     of rho, because the bracket is multiplied by 2 rho^3, not
     2 rho^2. Check 1 caught it before any claim was made: the
     instrument doing its job. DERIV-SLIP, journal entry.
  B. Sub-grain carry per direction (i = 1..8). carry_0 is folded into
     the rest population by the remainder rule, as before — the rest
     packet carries no momentum, so its own fractional part costs
     nothing to absorb there.

V: whole numbers (int packet counts); carry is a Fraction remainder,
   never a population. G: collide (integer equilibrium + carry, then
   stream) — force/stream inherited unchanged from Fluid. TH: still
   divisor (rho 0) refuses; a negative population is the scheme
   leaving its regime, refused by the check, never compounded.

Consequences to verify, not assume (check_carry.py):
  - mass exact every latch (rest remainder rule unchanged);
  - rest is a fixed point only in TIME-AVERAGE: instantaneous
    populations wander +-1 grain around equilibrium as the carry
    cycles (old "fixed point" claim is restated, RIGOR 4);
  - a 1-grain/node push PERSISTS (the old momentum floor is gone);
  - collide is faster (fewer Fraction operations per node);
  - the time-averaged Poiseuille profile is parabolic within 15%
    of the analytic curve — the claim that FAILED in v1, retried
    here with the carry, not loosened.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from fluid import Fluid, DIRS, mouth

# w_i = a_i / b_i
WB = [(4, 9),
      (1, 9), (1, 9), (1, 9), (1, 9),
      (1, 36), (1, 36), (1, 36), (1, 36)]


def feq_int(rho, jx, jy, i):
    """Equilibrium population for direction i, as an exact Fraction
    built from whole numbers only. Derivation in the module docstring."""
    dx, dy, _ = DIRS[i]
    c = dx * jx + dy * jy
    s = (2 * rho ** 3 + 6 * rho * rho * c + 9 * rho * c * c
         - 3 * rho * (jx * jx + jy * jy))
    a, b = WB[i]
    return F(a * s, 2 * b * rho * rho)


class CarryFluid(Fluid):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # carry[y][x][i]: fractional remainder the mouth left behind,
        # per direction. carry[*][*][0] stays 0: the rest population
        # absorbs the node's whole rounding remainder each latch.
        self.carry = [[[F(0)] * 9 for _ in range(self.w)]
                      for _ in range(self.h)]

    def total_momentum_carry(self):
        """Total momentum as populations PLUS carry: (jx, jy), Fractions.
        The carry is stored state — the part of the reading the mouth
        could not place yet — so the conserved quantity is pop+carry,
        not pop alone. Derivation: collide sends new_i + carry_i' to
        feq_i + carry_i exactly (mouth is undone by the remainder),
        and feq conserves momentum (sum c_i feq_i = j); streaming
        conserves pop momentum and leaves carries untouched. So with
        no force and no walls, pop+carry momentum is exactly conserved.
        A pop-only reading fluctuates as the carry cycles; the v1
        'momentum floor' was partly this measurement reading only the
        populations — in v1 there was no carry, so the momentum really
        was discarded; in v2 it is held, not lost."""
        jx = jy = F(0)
        for y in range(self.h):
            for x in range(self.w):
                a, b = self.momentum(x, y)
                jx += a
                jy += b
                for i, (dx, dy, _) in enumerate(DIRS):
                    jx += dx * self.carry[y][x][i]
                    jy += dy * self.carry[y][x][i]
        return jx, jy

    def collide(self):
        """Transfer toward equilibrium, tau = 1, with sub-grain carry.
        Per node: integer equilibrium, mouth (target + carry), carry
        keeps the remainder; rest population takes rho - sum(new),
        so mass is exact. Books close per node, per latch."""
        for y in range(self.h):
            for x in range(self.w):
                pops = self.f[y][x]
                rho = sum(pops)
                if rho == 0:
                    continue
                jx, jy = self.momentum(x, y)
                car = self.carry[y][x]
                new = [0] * 9
                for i in range(1, 9):
                    target = feq_int(rho, jx, jy, i) + car[i]
                    n = mouth(target)
                    car[i] = target - n
                    new[i] = n
                new[0] = rho - sum(new[1:])  # remainder carried, mass exact
                car[0] = F(0)
                self.f[y][x] = new
