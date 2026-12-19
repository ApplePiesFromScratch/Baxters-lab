import sys, itertools
sys.path.insert(0, sys.argv[1])
from carrierlib.finite import laws
PLANT = "--plant" in sys.argv
P = range(4)
def orders():
    pairs = [(i, j) for i in P for j in P if i != j]
    for bits in itertools.product([0, 1], repeat=len(pairs)):
        le = {(i, i) for i in P} | {p for p, b in zip(pairs, bits) if b}
        if any((j, i) in le for (i, j) in le if i != j): continue          # antisymmetric
        if any((i, k) not in le for (i, j) in le for (j2, k) in le if j == j2): continue  # transitive
        yield le
def bound(le, x, y, up):
    cands = [z for z in P if ((x, z) in le and (y, z) in le) if up] if up else [z for z in P if (z, x) in le and (z, y) in le]
    best = [z for z in cands if all(((z, w) in le) if up else ((w, z) in le) for w in cands)]
    return best[0] if len(best) == 1 else None
invs = []
for perm in itertools.permutations(P):
    if all(perm[perm[i]] == i for i in P) and all(perm[i] != i for i in P): invs.append(perm)
if PLANT: invs = [tuple(P)]  # identity NOT: has fixed points
found, passing = 0, []
for le in orders():
    meet = {(x, y): bound(le, x, y, False) for x in P for y in P}
    join = {(x, y): bound(le, x, y, True) for x in P for y in P}
    if None in meet.values() or None in join.values(): continue
    top = [z for z in P if all((w, z) in le for w in P)][0]
    for inv in invs:
        found += 1
        L = laws(tuple(P), lambda v, inv=inv: inv[v], lambda a, b, m=meet: m[(a, b)], lambda a, b, j=join: j[(a, b)], {top})
        fixed = [v for v in P if inv[v] == v]
        if all(L.values()) and not fixed:
            # check product shape: exactly two atoms, top = join of atoms, atoms complementary
            bot = [z for z in P if all((z, w) in le for w in P)][0]
            atoms = [z for z in P if z not in (bot, top) and all(w in (bot, z) for w in P if (w, z) in le)]
            passing.append((len(atoms), sorted(le)))
print(f"lattice structures with candidate NOT: {found}; passing all 15 laws with no fixed point: {len(passing)}")
print("atom counts of passing:", sorted({a for a, _ in passing}))
ok = len(passing) > 0 and all(a == 2 for a, _ in passing)
print("K13:", "SURVIVES (every passing V is the 2-atom product)" if ok else "FIRES")
sys.exit(0 if ok else 1)
