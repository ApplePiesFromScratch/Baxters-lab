import sys, itertools
from fractions import Fraction as Fr
sys.path.insert(0, sys.argv[1]); from carrierlib.finite import laws
PLANT = "--plant" in sys.argv
U, Z = Fr(1), Fr(0)
inner = [Fr(k, 12) for k in range(1, 12) if (PLANT or Fr(k, 12) != Fr(1, 2))]
half = [x for x in inner if x < Fr(1, 2)]
cands, fails = [], {}
for r in range(len(half) + 1):
    for S in itertools.combinations(half, r):
        V = tuple(sorted({Z, U} | set(S) | {U - x for x in S}))
        if any(U - v == v for v in V): continue
        L = laws(V, lambda v: U - v, min, max, (U,))
        cands.append(V)
        bad = tuple(k for k, ok in L.items() if not ok)
        fails[bad] = fails.get(bad, 0) + 1
print(f"V passing the note's two demands (involutive 1-v, no fixed point): {len(cands)}")
print("other than {0,1}:", len([V for V in cands if V != (Z, U)]), " example:", [str(x) for x in cands[1]] if len(cands) > 1 else None)
print("laws failed, by pattern -> count:", {k: v for k, v in fails.items()})
passing = [V for V in cands if all(laws(V, lambda v: U - v, min, max, (U,)).values())]
print("passing all 15:", [[str(x) for x in V] for V in passing])
if PLANT:
    seen_half = any(Fr(1, 2) in V for V in cands); print("PLANT: 1/2 admitted into a candidate:", seen_half); sys.exit(1 if not seen_half else 0)
