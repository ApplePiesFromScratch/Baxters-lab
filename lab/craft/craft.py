#!/usr/bin/env python3
"""craft.py — problems and constructions for RELATIONCRAFT.

The game presents problems; the tools are relations. Closure is the
books closing and the target reading landing — not mastery, which is
a claim that presumes to know the limits of the doing and the context
before either has been read.

Problems:
  1. CONDUIT    — a clamped source at the left; a place at the right
                  must read >= target within N latches. Tool: conduct.
  2. EQUALISER  — two reservoirs must read equal (within 1 grain) and
                  hold. Tool: conduct between them, nothing else.
  3. GATE       — quantity must reach the sink only after a control
                  reservoir fills past a threshold. Tool: valve.
  4. DIODE      — novelty mechanic: construct a one-way relation from
                  primitives and prove it (forward flow > 0, backward
                  flow == 0). Not in the base set; the player builds it.
  5. OSCILLATOR — novelty mechanic: two cross-coupled valves that
                  trade quantity back and forth and never settle.
                  Closure is a pattern that holds, not a rest state.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from world import World

def problem_conduit():
    """Source clamped at (0,2)=1000; place (9,2) must read >= 400."""
    w = World(10, 5)
    w.clamp(0, 2, 0, 1000)
    for x in range(9):
        w.conduct((x, 2), (x + 1, 2), cur=0, g=F(1, 2))
    before = [w.total(0), w.total(1)]
    cb = list(w.clamp_books)
    for _ in range(60):
        w.latch()
    return w, w.q[2][9][0] >= 400 and w.books_close(before, cb), w.q[2][9][0]

def problem_equaliser():
    """Reservoirs (1,1)=800 and (8,1)=0 must read equal within 1."""
    w = World(10, 3)
    w.q[1][1][0] = 800
    for x in range(1, 8):
        w.conduct((x, 1), (x + 1, 1), cur=0, g=F(1, 2))
    before = [w.total(0), w.total(1)]
    cb = list(w.clamp_books)
    for _ in range(200):
        w.latch()
    a, b = w.q[1][1][0], w.q[1][8][0]
    return w, abs(a - b) <= 1 and w.books_close(before, cb), (a, b)

def problem_gate():
    """Sink (9,2) must stay 0 while control is low, then fill once the
    control reservoir (0,0, current 1) is clamped past threshold."""
    w = World(10, 5)
    w.clamp(0, 2, 0, 1000)
    w.clamp(0, 0, 1, 0)          # control low
    for x in range(4):
        w.conduct((x, 2), (x + 1, 2), cur=0, g=F(1, 2))
    # the gate: valve from (4,2) to (5,2), gated by current 1 at (4,2);
    # control current is conducted along the top row to (4,0)... simpler:
    # gate reads current 1 at its source; fill current 1 at (4,2) via a
    # control conduit on row 0 then down. For the problem, clamp the
    # control reading at the gate source directly in phase 2.
    w.valve((4, 2), (5, 2), cur=0, g=F(1, 2), ctrl=1, thr=50)
    for x in range(5, 9):
        w.conduct((x, 2), (x + 1, 2), cur=0, g=F(1, 2))
    for _ in range(30):
        w.latch()
    sink_closed = w.q[2][9][0]
    w.clamp(4, 2, 1, 100)        # control past threshold: gate opens
    for _ in range(60):
        w.latch()
    sink_open = w.q[2][9][0]
    return w, sink_closed == 0 and sink_open >= 200, (sink_closed, sink_open)

def problem_diode():
    """Novelty mechanic: a one-way relation built from a rule over
    readings. Forward: source 1000 -> sink fills. Backward: sink
    clamped high, source low, nothing flows back."""
    def diode_rule(qa, qb, world):
        # transfer only down the difference, never up it
        return F(1, 2) * (qa - qb) if qa > qb else F(0)
    w = World(4, 1)
    w.clamp(0, 0, 0, 1000)
    w.custom((0, 0), (1, 0), 0, diode_rule, name="diode")
    w.custom((1, 0), (2, 0), 0, diode_rule, name="diode")
    w.custom((2, 0), (3, 0), 0, diode_rule, name="diode")
    for _ in range(60):
        w.latch()
    forward = w.q[0][3][0]
    # backward test: fresh world, sink clamped, source empty
    w2 = World(4, 1)
    w2.clamp(3, 0, 0, 1000)
    w2.custom((0, 0), (1, 0), 0, diode_rule, name="diode")
    w2.custom((1, 0), (2, 0), 0, diode_rule, name="diode")
    w2.custom((2, 0), (3, 0), 0, diode_rule, name="diode")
    for _ in range(60):
        w2.latch()
    backward = w2.q[0][0][0]
    return w, forward >= 400 and backward == 0, (forward, backward)

def problem_oscillator():
    """Novelty mechanic: a hysteresis relay. Two places, one relation
    that moves a FIXED amount per latch in the phase direction and
    flips phase at thresholds — a thermostat. Closure: the reading
    at A crosses its mean at least 4 times in 200 latches and books
    close throughout (no clamp: the pattern holds on conserved
    quantity alone).
    First attempt was a proportional relay (move 1/4 of the
    difference toward the lower place): it settled — every swing
    halves, geometric decay, 1 crossing in 200 latches. Proportional
    feedback rests; hysteresis does not. Recorded, not hidden."""
    w = World(2, 1)
    w.q[0][0][0] = 1000
    state = {"phase": 1}  # +1: flow A->B, -1: flow B->A
    def relay(qa, qb, world):
        if state["phase"] > 0 and qa <= 400:
            state["phase"] = -1
        elif state["phase"] < 0 and qa >= 600:
            state["phase"] = 1
        return state["phase"] * 100
    w.custom((0, 0), (1, 0), 0, relay, name="hysteresis-relay")
    before = [w.total(0), w.total(1)]
    cb = list(w.clamp_books)
    readings = []
    for _ in range(200):
        w.latch()
        readings.append(w.q[0][0][0])
    mean = sum(readings) / len(readings)
    crossings = sum(1 for a, b in zip(readings, readings[1:])
                    if (a - mean) * (b - mean) < 0)
    return w, crossings >= 4 and w.books_close(before, cb), (crossings, round(mean, 1))

PROBLEMS = [
    ("CONDUIT", problem_conduit),
    ("EQUALISER", problem_equaliser),
    ("GATE", problem_gate),
    ("DIODE (novelty)", problem_diode),
    ("OSCILLATOR (novelty)", problem_oscillator),
]

if __name__ == "__main__":
    for name, fn in PROBLEMS:
        w, ok, detail = fn()
        print(f"  {'CLOSED' if ok else 'OPEN  '} {name}: {detail} "
              f"(latches {w.latches}, clamp books {w.clamp_books})")
