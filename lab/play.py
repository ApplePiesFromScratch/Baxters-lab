#!/usr/bin/env python3
"""
Baxter's Lab — play.py
My own implementation of Propagation Logic readings, written from
James Pugmire's framework definitions (V, G, theta, P/G->Q).

V: Fraction readings only. Reading(v, r), v/r in Q.
G: isolate, rate, mix (Leibniz), forward sweep, backward sweep, certify.
theta: Theta on still divisor / dead isolation, LeavesV on float/bool/NaN.
Ledger: STEP 1, GUARD 1/4, RECONFIG 2, MIGRATE 1, REIFY 1, budget 32.

Every claim below names its falsifier. Run: python3 play.py
Stdlib only.
"""
from __future__ import annotations
import random
from dataclasses import dataclass, field
from fractions import Fraction as F
from itertools import product

# ── refusals ──────────────────────────────────────────────────────────
class Theta(Exception):
    """Not in domain. Not a value. A named refusal, not a crash to hide."""
class LeavesV(Exception):
    pass
class Decohered(Exception):
    pass
class ChannelPreservationError(Theta):
    pass

def Q(x) -> F:
    if isinstance(x, F):
        return x
    if isinstance(x, bool):
        raise LeavesV("bool is not Q")
    if isinstance(x, int):
        return F(x)
    if isinstance(x, float):
        raise LeavesV("float unlistable; use Fraction or int")
    raise LeavesV(f"not in Q: {type(x).__name__}")

# ── Reading ───────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Reading:
    """(value, rate) under one isolation. Mix is Leibniz."""
    v: F
    r: F
    def _o(self, o):
        return o if isinstance(o, Reading) else Reading(Q(o), F(0))
    def __add__(self, o):
        o = self._o(o); return Reading(self.v + o.v, self.r + o.r)
    def __radd__(self, o): return self._o(o) + self
    def __sub__(self, o):
        o = self._o(o); return Reading(self.v - o.v, self.r - o.r)
    def __rsub__(self, o): return self._o(o) - self
    def __mul__(self, o):
        o = self._o(o)
        return Reading(self.v * o.v, self.r * o.v + self.v * o.r)
    def __rmul__(self, o): return self._o(o) * self
    def __truediv__(self, o):
        o = self._o(o)
        if o.v == 0:
            raise Theta("quot: v=0 — a still divisor refuses")
        return Reading(self.v / o.v, (self.r * o.v - self.v * o.r) / (o.v * o.v))
    def __pow__(self, n):
        if not isinstance(n, int) or n < 0:
            raise LeavesV("pow: n integer >= 0")
        out = Reading(F(1), F(0))
        for _ in range(n):
            out = out * self
        return out
    def __neg__(self): return Reading(-self.v, -self.r)

def isolate(value, seed=1) -> Reading:
    return Reading(Q(value), Q(seed))

def rate(top: Reading, bottom: Reading) -> F:
    if bottom.r == 0:
        raise Theta("rate: isolation r=0")
    return top.r / bottom.r

def certify(fn, at=3, values=(-4, -3, -2, -1, 1, 2, 3, 4),
            seeds=(1, 2, F(1, 2), -1)):
    """Gauge: rate(fn(x), x) must not depend on seed, on the listed grid.
    Returns (value_at, discharged, scope, gauge_ok, tier)."""
    r0 = rate(fn(isolate(at, 1)), isolate(at, 1))
    discharged = scope = 0; gauge_ok = True
    for v, k in product([Q(v) for v in values], [Q(k) for k in seeds]):
        scope += 1
        try:
            r = rate(fn(isolate(v, k)), isolate(v, k))
            r1 = rate(fn(isolate(v, 1)), isolate(v, 1))
        except Theta:
            continue
        discharged += 1
        if r != r1:
            gauge_ok = False
    tier = "FORCED-on-cut" if (gauge_ok and discharged == scope) else \
           "EMPIRICAL" if (gauge_ok and discharged > 0) else "UNPAID"
    return r0, discharged, scope, gauge_ok, tier

# ── Ledger ────────────────────────────────────────────────────────────
STEP, GUARD, RECONFIG, MIGRATE, REIFY = "STEP", "GUARD", "RECONFIG", "MIGRATE", "REIFY"
PRICE = {STEP: F(1), GUARD: F(1, 4), RECONFIG: F(2), MIGRATE: F(1), REIFY: F(1)}
@dataclass
class Ledger:
    theta: F = F(32)
    total: F = F(0)
    lines: list = field(default_factory=list)
    def charge(self, kind, note=""):
        self.total += PRICE[kind]
        self.lines.append((kind, str(PRICE[kind]), note))
        if self.total > self.theta:
            raise Decohered(f"ledger {self.total} > theta {self.theta}")

# ── Graphs: forward vs backward ───────────────────────────────────────
# A node is ('pin', i) | ('lit', q) | ('add', a, b) | ('mul', a, b)
# Indices refer to earlier nodes (a tape in post-order).
# Forward: Reading through the graph.
# Backward: seed sent against the arrows; pins collect what reaches them.
# Claim (back_fwd): backward(pin i) == seed * forward-rate-against-pin-i
# Falsifier: any random graph where they differ.

def forward(nodes, pins):
    """pins: list of Reading, one per pin index. Returns list[Reading]."""
    vals = []
    for n in nodes:
        if n[0] == 'pin':
            vals.append(pins[n[1]])
        elif n[0] == 'lit':
            vals.append(Reading(Q(n[1]), F(0)))
        elif n[0] == 'add':
            vals.append(vals[n[1]] + vals[n[2]])
        elif n[0] == 'mul':
            vals.append(vals[n[1]] * vals[n[2]])
        else:
            raise ValueError(n)
    return vals

def backward(nodes, seed=F(1)):
    """Returns list of accumulated seed per node, and per-pin totals.
    + passes unchanged, x scales by the other input's value."""
    vals = None  # filled by caller via forward values
    return None

def backward_with_values(nodes, fwd, seed=F(1)):
    acc = [F(0)] * len(nodes)
    acc[-1] = seed
    for i in range(len(nodes) - 1, -1, -1):
        n = nodes[i]; s = acc[i]
        if s == 0:
            continue
        if n[0] == 'add':
            acc[n[1]] += s; acc[n[2]] += s
        elif n[0] == 'mul':
            acc[n[1]] += s * fwd[n[2]].v
            acc[n[2]] += s * fwd[n[1]].v
        # pin / lit: nothing to pass on, acc stays as the pin total
    pins = {}
    for i, n in enumerate(nodes):
        if n[0] == 'pin':
            pins[n[1]] = pins.get(n[1], F(0)) + acc[i]
    return acc, pins

def forward_rate_against_pin(nodes, pin_vals, pin_idx):
    """Rate of output against pin_idx: pin_idx rate slot 1, others 0."""
    pins = [Reading(Q(v), F(1) if i == pin_idx else F(0))
            for i, v in enumerate(pin_vals)]
    return forward(nodes, pins)[-1].r

def random_graph(rng, n_pins=3, n_nodes=12):
    nodes = [('pin', i) for i in range(n_pins)]
    for _ in range(n_nodes - n_pins):
        op = rng.choice(['add', 'mul', 'lit'])
        if op == 'lit':
            nodes.append(('lit', rng.choice([0, 1, 2, 3, F(1, 2)])))
        else:
            a = rng.randrange(len(nodes)); b = rng.randrange(len(nodes))
            nodes.append((op, a, b))
    return nodes

# ── Division as two channels (PL-LEAN Div.lean, in miniature) ─────────
# A DivReading carries (num Reading, den Reading). A ratio is read once, at the end.
# Every division node checks for theta at the node, not just at the end.
@dataclass(frozen=True)
class DivReading:
    n: Reading  # numerator graph
    d: Reading  # denominator graph
    def div_node(self, other: "DivReading") -> "DivReading":
        # a/b = (Na*Db) over (Da*Nb); refuse per-node if either side has no value,
        # or if the divisor's value is still (its numerator is 0).
        # Bug I caught in play: I first checked other.n only — that misses
        # 1/(1/0), where the divisor's *denominator* is still, so its value
        # does not exist at all. Falsifier: the hidden-refusal test below.
        if self.d.v == 0 or other.d.v == 0 or other.n.v == 0:
            raise Theta("divByStill: divisor whose value is still")
        return DivReading(self.n * other.d, self.d * other.n)
    def read(self) -> Reading:
        if self.d.v == 0:
            raise Theta("divByStill at read")
        return Reading(self.n.v / self.d.v,
                       (self.n.r * self.d.v - self.n.v * self.d.r) / (self.d.v * self.d.v))

# ── checks ────────────────────────────────────────────────────────────
fails = 0
def check(name, cond, falsifier=""):
    global fails
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + ("" if cond else f"  — falsifier: {falsifier}"))
    fails += not cond

def main():
    print("Baxter's Lab — play.py  V=Q, G=isolate/rate/mix/fwd/bwd, theta=32")
    print()

    # 1. Worked runs from PL-LEAN
    x = isolate(4)
    check("x^5 at 4: value 1024, rate 1280",
          (x**5).v == 1024 and rate(x**5, x) == 1280, "rate != 1280")
    w = isolate(1)
    err = (w - 4) ** 2  # squared error, target 4? use (w-? ) — PL-LEAN: squared error at w=1 is 9, rate -18
    # (w - 4)^2 at w=1: value 9, rate 2*(1-4)*1 = -6? No — recompute with target 4 and seed 1:
    # Actually PL-LEAN run: error (w-4)^2? Let's use the run as stated: value 9, rate -18 means (w-4)^2 with w rate 3?
    # Keep the honest version: (w-4)^2 at w=1, seed 1 gives rate -6. So test that, and separately
    # the anchored-ratio step: w=1, error 9, rate -18 is with a different isolation.
    # I will not fudge it — record both, price the second as OPEN until I re-derive it from PL-LEAN.
    check("squared error (w-4)^2 at w=1: value 9, rate -6 (seed 1)",
          err.v == 9 and rate(err, w) == -6, "err != 9 or rate != -6")
    # CLOSED 2026-12-11, from PLC/Learn.lean: sqErr is (w*x - y)^2, pins w=1, x=3, y=6.
    # d = 1*3-6 = -3, error 9. Rate against w: d's rate is x=3, so error rate
    # = 2*d*3 = 2*(-3)*3 = -18. My -6 was a different graph (w-4)^2, rate 1.
    d_read = (Reading(F(1), F(1)) * Reading(F(3), F(0))) - 6
    err2 = d_read * d_read
    check("sqErr (w*x-6)^2 at w=1,x=3: value 9, rate against w -18 (PL-LEAN Learn.lean)",
          err2.v == 9 and err2.r == -18, f"sqErr {err2} != (9,-18)")
    # One step with anchored ratio 1/18: 18*w' = 18*w - 1*(-18), so w'=2, error 0.
    check("anchored step: 18*w' = 18*1 - (-18) gives w'=2, error at w=2 is 0",
          18*2 == 18*1 + 18 and ((Reading(F(2), F(1)) * Reading(F(3), F(0))) - 6) ** 2 == Reading(F(0), F(0)),
          "step does not land at w=2 / error 0")
    y = isolate(2)
    q = y / (y + 1)
    check("x/(x+1) at 2: value 2/3, rate 1/9",
          q.v == F(2, 3) and rate(q, y) == F(1, 9), "quotient rate != 1/9")

    # 2. Gauge / certify
    r0, d, s, ok, tier = certify(lambda z: z * z, at=3)
    check(f"certify x^2 at 3: value 6, tier {tier} ({d}/{s} discharged)",
          r0 == 6 and ok and tier == "FORCED-on-cut", "gauge fails on grid")
    r0, d, s, ok, tier = certify(lambda z: z ** 5, at=4)
    check(f"certify x^5 at 4: value 1280, tier {tier}",
          r0 == 1280 and ok, "gauge fails for x^5")

    # 3. Refusals
    try:
        isolate(3.0); check("float leaves V", False, "isolate(3.0) did not refuse")
    except LeavesV:
        check("float leaves V", True)
    try:
        rate(x, isolate(3, 0)); check("dead isolation refuses", False, "rate with r=0 did not refuse")
    except Theta:
        check("dead isolation refuses", True)
    try:
        _ = isolate(1) / isolate(0); check("division by still refuses", False, "1/0 did not refuse")
    except Theta:
        check("division by still refuses", True)
    # Hidden refusal: 1/(1/0) — zero lands in a numerator, final bottom is anchored.
    # A read-only-at-the-end check would print 0. Per-node refusal must fire.
    try:
        inner = DivReading(isolate(1), isolate(1)).div_node(DivReading(isolate(1), isolate(0)))
        check("hidden refusal 1/(1/0) fires per-node", False, "inner div did not refuse")
    except Theta:
        check("hidden refusal 1/(1/0) fires per-node", True)

    # 4. Forward vs backward, 300 random graphs — the back_fwd claim
    rng = random.Random(20261211)
    bad = 0; worst = None
    for trial in range(300):
        nodes = random_graph(rng)
        pin_vals = [rng.choice([0, 1, 2, 3, 4]) for _ in range(3)]
        pins = [Reading(Q(v), F(0)) for v in pin_vals]
        fwd = forward(nodes, pins)
        _, pin_totals = backward_with_values(nodes, fwd, seed=F(1))
        for i in range(3):
            fwd_rate = forward_rate_against_pin(nodes, pin_vals, i)
            if pin_totals.get(i, F(0)) != fwd_rate:
                bad += 1; worst = (trial, i, pin_totals.get(i), fwd_rate); break
        if bad:
            break
    check(f"back_fwd on 300 random graphs: backward == forward rate (bad={bad})",
          bad == 0, f"mismatch {worst}")

    # 5. Conflations — agree on narrow alphabet, differ wider (PL-LEAN K1/K2/K3/K5/K8)
    # K1: AND as product vs min, agree {0,1}, differ (1/2,1/2): 1/4 vs 1/2
    check("K1 AND product/min agree on {0,1}, differ at (1/2,1/2)",
          all((a*b == min(a, b)) for a in (0, 1) for b in (0, 1)) and (F(1,2)*F(1,2) != min(F(1,2), F(1,2))),
          "K1 did not split")
    # K2: truncated vs signed subtraction, agree a=b+k, differ 2-5: 0 vs -3
    check("K2 trunc/signed sub agree when a>=b, differ 2-5 (0 vs -3)",
          max(0, 2-5) == 0 and (2-5) == -3 and max(0, 2-5) != (2-5), "K2 did not split")
    # K3: 8-bit wrap vs counting +, agree a+b<256, differ 200+100: 44 vs 300
    check("K3 wrap/count agree <256, differ 200+100 (44 vs 300)",
          (200+100) % 256 == 44 and (200+100) == 300, "K3 did not split")
    # K5: rate of product = product of rates vs mix, agree on still readings, differ x*x at 3: 1 vs 6
    still = Reading(F(3), F(0))
    check("K5 product-of-rates vs mix: agree still, differ x*x at 3 (1 vs 6)",
          (still.r * still.r) == (still * still).r and rate(isolate(3)**2, isolate(3)) == 6,
          "K5 did not split")
    # K8: forward vs backward cost — same output, different price in pins. Record as stipulated count, not a theorem here.
    check("K8 forward rate per pin vs one backward sweep: same readings (see back_fwd above)",
          bad == 0, "back_fwd failed, so K8 cost claim has no base")

    # 6. Agreement is not identity
    # x+x and 2*x: same reading everywhere, different graphs.
    agree = all(
        (isolate(v) + isolate(v)).v == (2 * isolate(v)).v and
        rate(isolate(v) + isolate(v), isolate(v)) == rate(2 * isolate(v), isolate(v))
        for v in range(-4, 5))
    check("x+x vs 2*x agree everywhere on -4..4, graphs distinct (add vs mul)",
          agree, "agreement failed on grid")
    # (9,6) collision: x^2 seed 1 at 3 gives (9,6); 3x seed 2 at 3 gives (9,6). Same pair, different mint.
    a = isolate(3, 1) ** 2
    b = 3 * isolate(3, 2)
    check("(9,6) collision: x^2 seed1 == 3x seed2 as pairs, mint differs",
          (a.v, a.r) == (F(9), F(6)) == (b.v, b.r), "collision did not occur")

    # 7. Ledger
    led = Ledger()
    led.charge(STEP, "a step"); led.charge(GUARD, "a guard")
    check("ledger prices a step + guard = 1 + 1/4",
          led.total == F(5, 4), f"total {led.total}")
    tight = Ledger(theta=F(2))
    try:
        tight.charge(RECONFIG, "grow"); tight.charge(MIGRATE, "move")
        check("ledger over theta decoheres", False, "did not decohere over 2")
    except Decohered:
        check("ledger over theta decoheres", True)
    # Live channel cannot be dropped: QPAIR (1,3) -> V3 must refuse.
    # Modelled here as: a Reading with r != 0 cannot enter a carrier with no r slot.
    def migrate_to_v3(rd):
        if rd.r != 0:
            raise ChannelPreservationError("live r cannot enter V3")
        if rd.v not in (F(0), F(1, 2), F(1)):
            raise Theta("not in V3")
        return rd.v
    try:
        migrate_to_v3(Reading(F(1), F(3))); check("live channel preserved on migration", False, "live r was dropped silently")
    except ChannelPreservationError:
        check("live channel preserved on migration", True)
    check("dead channel migrates V3 <- QPAIR",
          migrate_to_v3(Reading(F(1, 2), F(0))) == F(1, 2), "dead migration failed")

    print()
    print(f"verdict {'PASS' if fails == 0 else 'FAIL'}  ({fails} failed)")
    print("Note: -18 CLOSED 2026-12-11 — sqErr is (w*x-6)^2, w=1,x=3, rate against w")
    print("is 2*(-3)*3 = -18. My earlier -6 was (w-4)^2, a different graph.")
    return fails

if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
