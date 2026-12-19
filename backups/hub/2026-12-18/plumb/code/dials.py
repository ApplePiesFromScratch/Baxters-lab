import sys, itertools
sys.path.insert(0, sys.argv[1])          # path to framework/carriers
from carrierlib.finite import laws
# Boolean algebra on subsets of {x,y}: 0,a,b,1 as bitmasks 0,1,2,3
B4 = (0, 1, 2, 3); n4 = lambda v: 3 - v; a4 = lambda p, q: p & q; o4 = lambda p, q: p | q
B2 = (0, 1); n2 = lambda v: 1 - v; a2 = lambda p, q: p & q; o2 = lambda p, q: p | q
# plant: 4-chain 0<1<2<3, NOT reverses, AND=min, OR=max (De Morgan, not Boolean)
C4 = (0, 1, 2, 3); nc = lambda v: 3 - v; ac = min; oc = max
for name, V, N, A, O, D in [("2-element", B2, n2, a2, o2, {1}), ("4-element Boolean", B4, n4, a4, o4, {3}),
                            ("PLANT 4-chain", C4, nc, ac, oc, {3})]:
    L = laws(V, N, A, O, D)
    fixed = [v for v in V if N(v) == v]
    print(f"{name:20s} all 15 laws: {all(L.values())}  failing: {[k for k,v in L.items() if not v]}  NOT involutive: {all(N(N(v))==v for v in V)}  NOT fixed points: {fixed}")
# output = which formulas are designated everywhere; formulas in p,q up to depth 2 over NOT/AND/OR
def forms(d):
    if d == 0: return ["p", "q"]
    sub = forms(d - 1); out = set(sub)
    for s in sub: out.add(("not", s))
    for s, t in itertools.product(sub, sub): out.add(("and", s, t)); out.add(("or", s, t))
    return list(out)
def ev(f, env, N, A, O):
    if isinstance(f, str): return env[f]
    if f[0] == "not": return N(ev(f[1], env, N, A, O))
    return (A if f[0] == "and" else O)(ev(f[1], env, N, A, O), ev(f[2], env, N, A, O))
def taut(f, V, N, A, O, D):
    return all(ev(f, {"p": x, "q": y}, N, A, O) in D for x in V for y in V)
F = forms(2)
t2 = {f for f in F if taut(f, B2, n2, a2, o2, {1})}
t4 = {f for f in F if taut(f, B4, n4, a4, o4, {3})}
tc = {f for f in F if taut(f, C4, nc, ac, oc, {3})}
print(f"formulas checked: {len(F)}; tautologies V=2: {len(t2)}, V=4 Boolean: {len(t4)}, same set: {t2 == t4}")
print(f"PLANT 4-chain tautologies: {len(tc)}, same as V=2: {tc == t2}")
