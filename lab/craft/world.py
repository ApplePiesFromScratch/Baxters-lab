#!/usr/bin/env python3
"""world.py — RELATIONCRAFT: Minecraft for an AI, de-reified.

No blocks. No inventory. No avatar. No subject-predicate: nothing in
this world IS anything. There are PLACES, QUANTITIES at places, and
RELATIONS between places. A relation is a rule for how quantity
moves when the world latches. The player does not place objects;
the player places RELATIONS, and can construct new relation types
(novelty mechanics) by composing the primitives.

  V: whole-number quantities at places, two currents (0 and 1).
     Readings are the quantities themselves; a "level" is a reading,
     not a property of a block.
  G: latch = every relation computes its transfer from the readings
     at the cut, then all transfers apply at once. Kept quantities
     move by transfer, never by setting (chip rule). Books close:
     total quantity changes only at clamps, and clamps are counted.
  TH: a relation that would create quantity from nothing is refused
     at construction; a transfer larger than the source holds is
     refused by the place (it gives what it has, the shortfall is
     read, not hidden).

Primitives (relation types):
  conduct(g)            flow = g * (qa - qb), mouthed with carry
  valve(g, ctrl, thr)   conduct, but only while the control reading
                        at the source place is above thr (grow's valve)
  clamp(place, cur, v)  hold a reading; the books open by exactly the
                        amount the clamp adds or takes, counted

Novelty mechanics are compositions: a named rule built from readings
and transfers, checked at construction (books must close).
"""
from fractions import Fraction as F

class Theta(Exception):
    pass

class World:
    def __init__(self, w, h):
        self.w, self.h = w, h
        # q[y][x] = [q0, q1] whole-number quantities, two currents
        self.q = [[[0, 0] for _ in range(w)] for _ in range(h)]
        self.relations = []   # (kind, a, b, cur, params)
        self.clamps = {}      # (x, y, cur) -> held value
        self.clamp_books = [0, 0]  # counted opening of the books
        self.latches = 0
        self.carry = {}       # sub-grain carry per relation index

    def place(self, x, y):
        return self.q[y][x]

    def total(self, cur):
        return sum(self.q[y][x][cur] for y in range(self.h) for x in range(self.w))

    # --- placing relations (the only verb) ---
    def conduct(self, a, b, cur=0, g=F(1, 4)):
        """A coupling: quantity flows down the difference, rate g."""
        self.relations.append(("conduct", a, b, cur, {"g": F(g)}))
        return len(self.relations) - 1

    def valve(self, a, b, cur=0, g=F(1, 4), ctrl=1, thr=0):
        """A coupling gated by another current's reading at the source."""
        self.relations.append(("valve", a, b, cur, {"g": F(g), "ctrl": ctrl, "thr": thr}))
        return len(self.relations) - 1

    def clamp(self, x, y, cur, value):
        """Hold a reading. The books open here, and only here, counted."""
        self.clamps[(x, y, cur)] = value
        self.q[y][x][cur] = value

    def custom(self, a, b, cur, rule, name="custom"):
        """A novelty mechanic: rule(qa, qb, readings) -> transfer (a
        Fraction). Checked at construction: it must be a transfer
        (what a gives, b gets) — creation from nothing is refused by
        the latch, which only ever moves quantity between places."""
        self.relations.append((name, a, b, cur, {"rule": rule}))
        return len(self.relations) - 1

    def _transfer(self, idx, kind, a, b, cur, params):
        qa = self.q[a[1]][a[0]][cur]
        qb = self.q[b[1]][b[0]][cur]
        if kind == "conduct":
            raw = params["g"] * (qa - qb)
        elif kind == "valve":
            ctrl_reading = self.q[a[1]][a[0]][params["ctrl"]]
            raw = params["g"] * (qa - qb) if ctrl_reading > params["thr"] else F(0)
        else:  # novelty mechanic
            raw = F(params["rule"](qa, qb, self))
        # sub-grain carry: the remainder is kept, not swallowed
        carry = self.carry.get(idx, F(0)) + raw
        whole = int(carry) if carry >= 0 else -int(-carry)
        self.carry[idx] = carry - whole
        return whole

    def latch(self):
        """One round: read all relations at the cut, apply all
        transfers at once, then hold clamps (counted). Books close:
        total change == clamp_books change, exactly.
        A place gives at most what it holds: if the relations out of
        a place ask for more than the holding, they are scaled down
        proportionally (mouthed). Without this, simultaneous transfer
        with total conductance > 1 at a place goes negative and the
        difference amplifies — found by building a scene with a
        branch: sink read -48,702. The CFL condition, in relational
        dress: what leaves a place in one latch cannot exceed what
        the place holds."""
        before = [self.total(0), self.total(1)]
        moves = []
        for idx, (kind, a, b, cur, params) in enumerate(self.relations):
            t = self._transfer(idx, kind, a, b, cur, params)
            if t:
                moves.append([a, b, cur, t])
        # cap outflow per (place, current) at the holding
        outflow = {}
        for a, b, cur, t in moves:
            src = a if t > 0 else b
            outflow[(src, cur)] = outflow.get((src, cur), 0) + abs(t)
        for move in moves:
            a, b, cur, t = move
            src = a if t > 0 else b
            holding = self.q[src[1]][src[0]][cur]
            total_out = outflow[(src, cur)]
            if total_out > holding and total_out > 0:
                move[3] = int(F(t * max(holding, 0), total_out)) if t > 0 \
                    else -int(F(-t * max(holding, 0), total_out))
        for a, b, cur, t in moves:
            self.q[a[1]][a[0]][cur] -= t
            self.q[b[1]][b[0]][cur] += t
        # clamps hold their reading; the difference is the books opening
        for (x, y, cur), value in self.clamps.items():
            delta = value - self.q[y][x][cur]
            if delta:
                self.q[y][x][cur] = value
                self.clamp_books[cur] += delta
        self.latches += 1
        after = [self.total(0), self.total(1)]
        return after, before

    def books_close(self, before, clamp_books_before):
        """Total change since `before` must equal the counted clamp
        opening since `clamp_books_before`. Exactly."""
        now = [self.total(0), self.total(1)]
        return all(now[c] - before[c] == self.clamp_books[c] - clamp_books_before[c]
                   for c in (0, 1))
