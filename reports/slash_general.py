# Second route: does Slash's connective derivation hold beyond W=3?
# Mirror PLC.Slash definitions for general finite W; exhaustive for W=4 patterns, sampled fields.
import itertools, random
def slash(P,G,W): return tuple(all((not G[w][v]) or P[v] for v in range(W)) for w in range(W))
def same(W): return tuple(tuple(w==v for v in range(W)) for w in range(W))
def onlyWhere(P,W): return tuple(tuple((w==v) and P[v] for v in range(W)) for w in range(W))
def imp(P,Q,W): return slash(Q,onlyWhere(P,W),W)
def neg(P,W): return imp(P,tuple([False]*W),W)
def or_(P,Q,W): return imp(neg(P,W),Q,W)
def and_(P,Q,W): return neg(imp(P,neg(Q,W),W),W)
def box(R,P,W): return slash(P,R,W)
def dia(R,P,W): return neg(box(R,neg(P,W),W),W)
random.seed(206)
for W in (1,2,3,4,5):
    pats=list(itertools.product([False,True],repeat=W))
    fields=[tuple(tuple(random.random()<0.5 for _ in range(W)) for _ in range(W)) for _ in range(60)]
    n=0
    for P in pats:
        assert slash(P,same(W),W)==P
        assert neg(P,W)==tuple(not x for x in P)
        for Q in pats:
            assert imp(P,Q,W)==tuple((not P[i]) or Q[i] for i in range(W))
            assert or_(P,Q,W)==tuple(P[i] or Q[i] for i in range(W))
            assert and_(P,Q,W)==tuple(P[i] and Q[i] for i in range(W))
            n+=1
        for R in fields:
            assert dia(R,P,W)==tuple(any(R[w][v] and P[v] for v in range(W)) for w in range(W))
    print(f"W={W}: patterns={len(pats)} pairs={n} fields={len(fields)} all connective readings hold")
print("PASS")
