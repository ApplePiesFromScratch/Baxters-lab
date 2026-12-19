#!/usr/bin/env python3
"""fluid.py — PL-Fluid: a whole-number lattice fluid, in my own way.
Learned from the lattice Boltzmann method (D2Q9, BGK), then de-reified:

  Standard LBM, as the clever people built it:
    - 9 populations f_i per node (floats), one per lattice direction.
    - Collision: relax toward equilibrium f_i^eq (Maxwell-Boltzmann,
      second order), f_i* = f_i - (f_i - f_i^eq)/tau.
    - Streaming: each f_i* moves one node along its direction.
    - Density rho = sum f_i, momentum rho*u = sum c_i f_i, pressure
      rho/3, viscosity nu = (tau - 1/2)/3. Navier-Stokes emerges at
      low Mach number. No pressure equation, no matrix to invert.

  What I stripped (de-reify):
    - "Fluid" as a substance with properties. Here a place holds
      whole-number PACKET COUNTS in 9 directions. Density is a count,
      momentum is a count, pressure is a reading (rho/3). Nothing is
      a property of a substance; everything is a reading of counts.
    - Float populations. Populations are integers (grains). The
      equilibrium is a reading (a Fraction); the move toward it is a
      TRANSFER of whole packets, mouth at the edge, remainder carried
      to the rest population — so mass is exact, never rounded away.
    - t as an independent variable. A latch is a round: collide,
      stream, read. The latch count is the only clock.
    - Velocity/pressure as fields to solve for. They are readings
      taken off the counts, never stored, never set from a formula
      of neighbours. Kept quantities move by transfer only (chip rule).

  V: whole numbers (int packet counts); readings are Fractions, taken
     only when read. G: collide (transfer toward equilibrium) then
     stream (transfer one place along the direction); walls bounce
     back; inlet/force are named clamps. TH: still divisor (rho 0)
     refuses; a packet that would leave the lattice is refused by
     the wall rule, never dropped.
  tau = 1 here: collision sets populations to the equilibrium,
  mouthed, remainder to the rest packet. Viscosity nu = 1/6.
"""
from fractions import Fraction as F

# D2Q9: (dx, dy, weight) — weights 4/9, 1/9, 1/36
DIRS = [(0, 0, F(4, 9)),
        (1, 0, F(1, 9)), (0, 1, F(1, 9)), (-1, 0, F(1, 9)), (0, -1, F(1, 9)),
        (1, 1, F(1, 36)), (-1, 1, F(1, 36)), (-1, -1, F(1, 36)), (1, -1, F(1, 36))]
OPP = [0, 3, 4, 1, 2, 7, 8, 5, 6]  # opposite direction index

def mouth(fr):
    """Nearest integer, half to even — the mouth, once, at the edge."""
    n, d = fr.numerator, fr.denominator
    q, r = divmod(n, d)
    if 2 * r > d or (2 * r == d and q % 2 == 1):
        q += 1
    return q

class Fluid:
    def __init__(self, w, h, rho0=64, walls='y'):
        self.w, self.h = w, h
        self.walls = walls
        # f[y][x][i]: whole-number packet counts. Start at rest:
        # equilibrium at u=0 is w_i * rho0, mouthed, remainder to rest.
        self.f = []
        for y in range(h):
            row = []
            for x in range(w):
                pops = [mouth(wi * rho0) for _, _, wi in DIRS]
                pops[0] += rho0 - sum(pops)
                row.append(pops)
            self.f.append(row)
        self.total0 = self.total_mass()

    def density(self, x, y):
        return sum(self.f[y][x])

    def momentum(self, x, y):
        jx = sum(self.f[y][x][i] * dx for i, (dx, dy, _) in enumerate(DIRS))
        jy = sum(self.f[y][x][i] * dy for i, (dx, dy, _) in enumerate(DIRS))
        return jx, jy

    def velocity(self, x, y):
        """A reading only: (jx/rho, jy/rho), Fractions, never stored."""
        rho = self.density(x, y)
        if rho == 0:
            raise ValueError("still place: no velocity reading")
        jx, jy = self.momentum(x, y)
        return F(jx, rho), F(jy, rho)

    def total_mass(self):
        return sum(sum(pops) for row in self.f for pops in row)

    def total_momentum(self):
        jx = jy = 0
        for y in range(self.h):
            for x in range(self.w):
                a, b = self.momentum(x, y)
                jx += a; jy += b
        return jx, jy

    def collide(self):
        """Transfer toward equilibrium, tau = 1: set to equilibrium,
        mouthed; the rounding remainder goes to the rest packet, so
        mass at the node is exact. Books close per node."""
        for y in range(self.h):
            for x in range(self.w):
                pops = self.f[y][x]
                rho = sum(pops)
                if rho == 0:
                    continue
                jx, jy = self.momentum(x, y)
                ux, uy = F(jx, rho), F(jy, rho)
                u2 = ux * ux + uy * uy
                new = []
                for i, (dx, dy, wi) in enumerate(DIRS):
                    cu = dx * ux + dy * uy
                    feq = wi * rho * (1 + 3 * cu + F(9, 2) * cu * cu - F(3, 2) * u2)
                    new.append(mouth(feq))
                new[0] += rho - sum(new)  # remainder carried, mass exact
                self.f[y][x] = new

    def stream(self):
        """Each packet moves one place along its direction — a transfer.
        Walls (top/bottom only) bounce back: a packet meeting a wall
        returns along its own path. Left/right wrap: the channel is
        periodic along x. Mass is exact by construction.
        BUG FOUND: the first version walled all four sides, so the
        channel was a closed box; the body force had nowhere to go,
        velocity grew, the truncated equilibrium went negative, and
        populations exploded exponentially (rho -2.4e9 by latch 50).
        Walls are a named choice: 'y' means top/bottom only."""
        w, h = self.w, self.h
        new = [[[0] * 9 for _ in range(w)] for _ in range(h)]
        for y in range(h):
            for x in range(w):
                for i, (dx, dy, _) in enumerate(DIRS):
                    n = self.f[y][x][i]
                    if n == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if self.walls == 'y' and (ny < 0 or ny >= h):
                        new[y][x][OPP[i]] += n  # bounce back
                    else:
                        new[ny % h][nx % w][i] += n
        self.f = new

    def force(self, grains):
        """Body force, a named clamp: each latch, move `grains` packets
        from the west population to the east population at every node.
        Mass unchanged (a transfer), momentum +2*grains per node."""
        for y in range(self.h):
            for x in range(self.w):
                pops = self.f[y][x]
                take = min(grains, pops[3])
                pops[3] -= take
                pops[1] += take

    def latch(self, force=0):
        """One round: collide, force (a Fraction of a grain per latch,
        carried — a grain is applied only when the carry reaches one),
        stream. Returns total mass (exact, always)."""
        self.collide()
        if force:
            self._force_carry = getattr(self, "_force_carry", F(0)) + F(force)
            while self._force_carry >= 1:
                self.force(1)
                self._force_carry -= 1
        self.stream()
        return self.total_mass()
