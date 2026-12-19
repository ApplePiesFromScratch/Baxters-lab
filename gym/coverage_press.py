#!/usr/bin/env python3
"""coverage_press.py — witness hunts at rising depth, shrinking budget.

V: champion pairs prod(x-k)=0 (k=0..n) vs True; witness is n+1.
G: probe schedules. θ: budget of probes; witness found or not.
Trains: coverage floor (boundary-first schedule) vs naive order.
Metric: smallest budget that finds the witness, per depth n.
Plant: a schedule that never probes n+1 must miss (caught by design).
"""
def witness_of(n):
    return n + 1

def probes_naive(n, budget):
    return list(range(budget))  # 0,1,2,... in order

def probes_floor(n, budget):
    # coverage floor: boundaries and extremes first, then fill
    cands = [n + 1, 0, -1, n, 1, -n - 1, n + 2]
    seen = []
    for c in cands:
        if c not in seen:
            seen.append(c)
    k = 2
    while len(seen) < budget:
        if k not in seen:
            seen.append(k)
        k += 1
    return seen[:budget]

def min_budget(n, schedule, cap=400):
    w = witness_of(n)
    for b in range(1, cap + 1):
        if w in schedule(n, b):
            return b
    return None

if __name__ == "__main__":
    for n in [5, 10, 20, 50, 100]:
        bn = min_budget(n, probes_naive)
        bf = min_budget(n, probes_floor)
        print(f"depth n={n}: witness {witness_of(n)}; naive budget {bn}, floor budget {bf}")
    # plant: schedule capped below witness must miss
    plant = probes_naive(50, 10)
    print("plant (naive budget 10, n=50) misses witness:", witness_of(50) not in plant)
