"""Rigor check: does involutive + fixed-point-free NOT force |V|=2?

Exact enumeration. Every count printed is computed, nothing recalled.
"""
from fractions import Fraction as Fr
from itertools import permutations

def involutions_fpf(n):
    """All fixed-point-free involutions on {0..n-1}, as tuples."""
    out = []
    for p in permutations(range(n)):
        if all(p[p[i]] == i and p[i] != i for i in range(n)):
            out.append(p)
    return out

def check_not(n, f):
    """Return (involutive, fixed_point_free)."""
    inv = all(f[f[i]] == i for i in range(n))
    fpf = all(f[i] != i for i in range(n))
    return inv, fpf

print("== B1: fixed-point-free involutions by cardinality ==")
for n in range(1, 9):
    invs = involutions_fpf(n)
    print(f"n={n}: {len(invs)} fixed-point-free involutions"
          + (f"  e.g. {invs[0]}" if invs else ""))

print("\n== B1 explicit counterexamples ==")
# V={0,1,2,3}, swap 0<->1, 2<->3
f = (1, 0, 3, 2)
print("V={0,1,2,3} NOT=(1,0,3,2):", check_not(4, f))
# infinite: Z, NOT(n)=n+1 even, n-1 odd
def fz(n): return n + 1 if n % 2 == 0 else n - 1
ok = all(fz(fz(n)) == n and fz(n) != n for n in range(-1000, 1001))
print("Z parity-swap, checked -1000..1000:", ok)
# V subset [0,1] closed under 1-v, fixed-point-free: {0, 1/4, 3/4, 1}
V = [Fr(0), Fr(1, 4), Fr(3, 4), Fr(1)]
ok = all((1 - v) in V and (1 - v) != v and 1 - (1 - v) == v for v in V)
print("V={0,1/4,3/4,1} NOT v=1-v:", ok)

print("\n== B2: premise pricing ==")
# P-antitone: chain 0<1<...<n-1, NOT antitone (reversal forced), fpf?
for n in range(2, 9):
    rev = tuple(n - 1 - i for i in range(n))
    inv, fpf = check_not(n, rev)
    print(f"chain n={n} reversal {rev}: involutive={inv} fpf={fpf}")

# P-Boolean: Boolean algebra 2^k as subsets of {0..k-1}; complement fpf?
for k in (1, 2, 3):
    elems = list(range(2 ** k))
    full = 2 ** k - 1
    comp = lambda a: full ^ a
    fpf = all(comp(a) != a for a in elems)
    inv = all(comp(comp(a)) == a for a in elems)
    lnc = all((a & comp(a)) == 0 for a in elems)
    lem = all((a | comp(a)) == full for a in elems)
    print(f"Boolean algebra |V|={2**k}: involutive={inv} fpf={fpf} "
          f"LNC={lnc} LEM={lem}")

# P-chain+LNC/LEM with min/max: which n admit antitone fpf NOT with
# min(v,NOT v)=0 and max(v,NOT v)=top for all v?
for n in range(2, 9):
    rev = tuple(n - 1 - i for i in range(n))
    lnc = all(min(i, rev[i]) == 0 for i in range(n))
    lem = all(max(i, rev[i]) == n - 1 for i in range(n))
    print(f"chain n={n} min/max: LNC={lnc} LEM={lem}")

# P-designation bivalence on BA4: designated D, NOT swaps D/complement?
elems = list(range(4)); full = 3
comp = lambda a: full ^ a
for D in [(3,), (3, 1), (3, 2), (3, 1, 2)]:
    swaps = all((comp(a) in D) == (a not in D) for a in elems)
    print(f"BA4 designated={D}: NOT swaps designated/undesignated: {swaps}")

print("\n== B3: minimal forcing candidates ==")
# Candidate: chain + LNC(value). Proof sketch checked mechanically:
# min(v,NOT v)=0 for all v, NOT involutive fpf, chain order.
# For each n, does ANY fpf involution (not just reversal) satisfy LNC?
for n in range(2, 9):
    good = [p for p in involutions_fpf(n)
            if all(min(i, p[i]) == 0 for i in range(n))]
    print(f"chain n={n}: fpf involutions satisfying LNC(min): {len(good)}")
# Candidate: LNC+LEM value identities on a lattice (not nec. chain):
# BA4 satisfies both (above) -> forces Boolean, not |V|=2.
# Candidate: NOT antitone + LNC on chain:
for n in range(2, 9):
    rev = tuple(n - 1 - i for i in range(n))
    print(f"chain n={n} antitone+LNC: "
          f"{all(min(i, rev[i]) == 0 for i in range(n))}")

print("\n== B4: plants ==")
# (a) involution with fixed point must be refused
inv, fpf = check_not(3, (1, 0, 2))
print(f"plant (a) NOT=(1,0,2) on n=3: involutive={inv} fpf={fpf} "
      f"-> refused: {not (inv and fpf)}")
# (b) non-involutive fpf map must be refused
inv, fpf = check_not(3, (1, 2, 0))
print(f"plant (b) NOT=(1,2,0) on n=3: involutive={inv} fpf={fpf} "
      f"-> refused: {not (inv and fpf)}")
# (c) odd n: zero fpf involutions
print("plant (c) odd n counts:",
      {n: len(involutions_fpf(n)) for n in (1, 3, 5, 7)})
