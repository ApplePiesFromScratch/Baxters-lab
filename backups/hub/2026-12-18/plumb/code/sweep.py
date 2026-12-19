import sys, itertools
from fractions import Fraction as Fr
sys.path.insert(0, sys.argv[1]); from carrierlib.finite import laws
PLANT = "--plant" in sys.argv
U, Z, H = Fr(1), Fr(0), Fr(1, 2)
neg = lambda v: U - v
PAIRS = {
 "min/max": (min, max),
 "luk": (lambda a, b: max(Z, a + b - U), lambda a, b: min(U, a + b)),
 "prod/psum": (lambda a, b: a * b, lambda a, b: a + b - a * b),
}
THETAS = {"theta=1": lambda v: v >= U, "D={v>1/2}": lambda v: v > H}
def cands(n):
    inner = [Fr(k, n) for k in range(1, n) if Fr(k, n) != H]
    half = [x for x in inner if x < H]
    for r in range(len(half) + 1):
        for S in itertools.combinations(half, r):
            yield tuple(sorted({Z, U} | set(S) | {U - x for x in S}))
res = {}
for n in (6, 8, 10, 12):
    for pn, (A, O) in PAIRS.items():
        for tn, th in THETAS.items():
            if PLANT: th = THETAS["theta=1"]
            tot = closed = passing = 0; pats = {}
            for V in cands(n):
                tot += 1
                sV = set(V)
                if not all(A(a, b) in sV and O(a, b) in sV for a in V for b in V): continue
                closed += 1
                D = tuple(v for v in V if th(v))
                L = laws(V, neg, A, O, D)
                bad = tuple(k for k, ok in L.items() if not ok)
                if not bad: passing += 1
                if V != (Z, U): pats[bad] = pats.get(bad, 0) + 1
            res[(n, pn, tn)] = (tot, closed, passing, pats)
            print(f"n={n:2} {pn:9} {tn:10} candidates={tot:3} closed={closed:3} pass15={passing:3} non-{{0,1}} fail patterns={pats}")
ok = True
for n in (6, 8, 10, 12):
    _, c, p, pats = res[(n, "min/max", "theta=1")]; ok &= p == 1 and set(pats) <= {("LEM",)}
    tot, c, p, pats = res[(n, "min/max", "D={v>1/2}")]; k16b = (p == c); ok &= k16b or PLANT
    if PLANT and not k16b: print("PLANT: K16b check fails with theta ignored"); sys.exit(1)
    _, c, p, pats = res[(n, "luk", "theta=1")]; ok &= all("LEM" not in b and "LNC" not in b and "ANDidem" in b for b in pats)
    _, c, p, pats = res[(n, "prod/psum", "theta=1")]; ok &= c == 1
print("K16 a-d all as predicted:", ok); sys.exit(0 if ok else 2)
