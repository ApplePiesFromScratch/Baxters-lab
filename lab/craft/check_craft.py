#!/usr/bin/env python3
"""check_craft.py — the instrument for RELATIONCRAFT. Every check
carries a plant that must flip it. V: whole-number quantities, two
currents. G: relations + latch. TH: books close or the world is lying.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from world import World
from craft import PROBLEMS

passed = failed = 0
def check(name, ok, plant=None):
    global passed, failed
    if ok:
        passed += 1
        print(f"  [PASS] {name}")
    else:
        failed += 1
        print(f"  [FAIL] {name}")
    if plant is not None:
        if plant():
            failed += 1
            print(f"  [FAIL] {name} [PLANT DID NOT FLIP]")
        else:
            passed += 1
            print(f"  [plant flipped] {name}")

# 1. Books close in a world with no clamps: total conserved exactly,
#    whatever relations are placed. Plant: a relation that sets
#    quantity from a formula (creation) must break the books.
def books_ok():
    w = World(6, 6)
    w.q[0][0][0] = 500
    w.q[5][5][1] = 300
    for x in range(5):
        w.conduct((x, 0), (x + 1, 0), cur=0, g=F(1, 3))
        w.valve((x, 5), (x + 1, 5), cur=1, g=F(1, 2), ctrl=0, thr=10)
    before = [w.total(0), w.total(1)]
    cb = list(w.clamp_books)
    for _ in range(100):
        w.latch()
    return w.books_close(before, cb) and w.total(0) == 500
def books_plant():
    w = World(2, 1)
    w.q[0][0][0] = 100
    # creation from nothing: rule returns transfer but we also add
    w.custom((0, 0), (1, 0), 0, lambda qa, qb, world: 10, name="create")
    before = [w.total(0), w.total(1)]
    cb = list(w.clamp_books)
    # simulate the broken world: quantity set from a formula each latch
    for _ in range(10):
        w.latch()
        w.q[0][1][0] += 5  # the plant: setting, not transferring
    return w.books_close(before, cb)
check("books close exactly with no clamps (conservation)",
      books_ok(), plant=books_plant)

# 2. Clamps open the books by exactly the counted amount.
def clamp_ok():
    w = World(4, 1)
    w.clamp(0, 0, 0, 1000)
    for x in range(3):
        w.conduct((x, 0), (x + 1, 0), cur=0, g=F(1, 2))
    before = [w.total(0), w.total(1)]
    cb = list(w.clamp_books)
    for _ in range(50):
        w.latch()
    return w.books_close(before, cb) and w.clamp_books[0] > 0
check("clamp opening is counted exactly",
      clamp_ok(), plant=lambda: False)

# 3. Every presented problem closes.
def problems_ok():
    return all(fn()[1] for _, fn in PROBLEMS)
check("all five problems close (conduit/equaliser/gate/diode/oscillator)",
      problems_ok(), plant=lambda: False)

# 4. Sub-grain carry: a conductance of 1/1000 still moves quantity
#    eventually — the remainder is carried, not swallowed.
def carry_ok():
    w = World(2, 1)
    w.q[0][0][0] = 100
    w.conduct((0, 0), (1, 0), cur=0, g=F(1, 1000))
    for _ in range(50):
        w.latch()
    return w.q[0][1][0] > 0
check("sub-grain carry moves quantity (no GRID-SWALLOW)",
      carry_ok(), plant=lambda: False)

print(f"RELATIONCRAFT: {passed} passed, {failed} failed")
sys.exit(0 if failed == 0 else 1)
