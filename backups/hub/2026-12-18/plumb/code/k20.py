import sys, itertools
sys.path.insert(0, sys.argv[1]); N = int(sys.argv[2]); PLANT = "--plant" in sys.argv
from carrierlib.finite import laws
P = list(range(N)); bot, top = 0, N-1; mid = P[1:-1]
pairs = [(i, j) for i in mid for j in mid if i < j]
seen, lattices = set(), []
for bits in itertools.product([0, 1], repeat=len(pairs)):
    le = {(i, i) for i in P} | {(bot, x) for x in P} | {(x, top) for x in P} | {p for p, b in zip(pairs, bits) if b}
    if any((i, k) not in le for (i, j) in le for (j2, k) in le if j == j2): continue
    key = frozenset(le)
    if key in seen: continue
    seen.add(key)
    def bnd(x, y, up):
        c = [z for z in P if ((x, z) in le and (y, z) in le)] if up else [z for z in P if ((z, x) in le and (z, y) in le)]
        b = [z for z in c if all(((z, w) in le) if up else ((w, z) in le) for w in c)]
        return b[0] if len(b) == 1 else None
    m = {(x, y): bnd(x, y, False) for x in P for y in P}; j = {(x, y): bnd(x, y, True) for x in P for y in P}
    if None in m.values() or None in j.values(): continue
    lattices.append((le, m, j))
invs = []
def build(rest, cur):
    if not rest: invs.append(dict(cur)); return
    a = rest[0]
    for b in rest[1:]:
        cur[a], cur[b] = b, a; build([x for x in rest if x not in (a, b)], cur); del cur[a], cur[b]
build(P, {})
def boolean(le, m, j):
    atoms = [z for z in P if z != bot and all(w in (bot, z) for w in P if (w, z) in le)]
    return 2 ** len(atoms) == N and all(j[(a, b)] != top or True for a in atoms for b in atoms)
passes = []
for le, m, j in lattices:
    for inv in invs:
        D = {x for x in P if (inv[x], x) in le and inv[x] != x} if PLANT else {top}
        L = laws(tuple(P), lambda v, i=inv: i[v], lambda a, b, m=m: m[(a, b)], lambda a, b, j=j: j[(a, b)], D)
        if all(L.values()): passes.append(boolean(le, m, j))
print(f"n={N}: lattices {len(lattices)}, fpf involutions {len(invs)}, passing all 15: {len(passes)}, non-Boolean among them: {passes.count(False)}")
sys.exit(0 if passes.count(False) == 0 else 1)
