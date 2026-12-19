#!/usr/bin/env python3
"""rebuild_grow.py — Baxter's rebuild of grow, from scratch, in my own way.
I read grow/net.py + learn.py, then closed them and wrote this from the
frame, to feel how it fits together. V: readings (value; rate) over Q.
G: settle (Gaussian elimination over readings), two_cut with beta=(0;1),
anchored step alpha = L / sum(sig^2). TH: still divisor = refusal;
still signal = no step; conductances whole grains, none below 0.
Then: T1 in my own lab — two-cut signal vs the adjoint gradient, on
random networks; and a cross-check that my two_cut agrees with grow's
own net.two_cut on the same shape (agreement recorded, not identity —
RIGOR 10: I also record the primitives, which are the same frame here
because I rebuilt from it; the check is that I transcribed it right).
"""
import random, sys, os
from fractions import Fraction as Fr

class Theta(Exception):
    pass

class R:
    """A reading: (value; rate). Mix is Leibniz."""
    __slots__ = ("v", "r")
    def __init__(self, v, r=0):
        self.v, self.r = Fr(v), Fr(r)
    def __add__(self, o):
        o = o if isinstance(o, R) else R(o)
        return R(self.v + o.v, self.r + o.r)
    __radd__ = __add__
    def __neg__(self):
        return R(-self.v, -self.r)
    def __sub__(self, o):
        return self + (-(o if isinstance(o, R) else R(o)))
    def __mul__(self, o):
        o = o if isinstance(o, R) else R(o)
        return R(self.v * o.v, self.v * o.r + self.r * o.v)
    __rmul__ = __mul__
    def __truediv__(self, o):
        o = o if isinstance(o, R) else R(o)
        if o.v == 0:
            raise Theta("divisor still")
        return R(self.v / o.v, (self.r * o.v - self.v * o.r) / (o.v * o.v))
    def __repr__(self):
        return f"({self.v}; {self.r})"

def solve(A, b):
    n = len(b)
    A = [row[:] for row in A]; b = b[:]
    for c in range(n):
        p = next((i for i in range(c, n) if A[i][c].v != 0), None)
        if p is None:
            raise Theta(f"free place {c} has nothing to settle against")
        A[c], A[p] = A[p], A[c]; b[c], b[p] = b[p], b[c]
        for i in range(c + 1, n):
            if A[i][c].v == 0 and A[i][c].r == 0:
                continue
            f = A[i][c] / A[c][c]
            for j in range(c, n):
                A[i][j] = A[i][j] - f * A[c][j]
            b[i] = b[i] - f * b[c]
    x = [R(0)] * n
    for i in range(n - 1, -1, -1):
        s = b[i]
        for j in range(i + 1, n):
            s = s - A[i][j] * x[j]
        x[i] = s / A[i][i]
    return x

def settle(n_clamped, edges, G, x, bias, beta=R(0), t=0):
    """edges: list of (p, q); G: readings per edge; x: clamped inputs;
    bias: clamped bias values. Free places are clamped..n-1, last is out."""
    n = n_clamped + len(bias) + (len(set([e for pair in edges for e in pair])) - n_clamped - len(bias))
    # simpler: n is the number of places, passed via the largest index
    n = max(max(p, q) for p, q in edges) + 1
    V = [R(v) for v in list(x) + list(bias)]
    k = n - n_clamped
    A = [[R(0) for _ in range(k)] for _ in range(k)]
    b = [R(0) for _ in range(k)]
    for (p, q), g in zip(edges, G):
        for here, there in ((p, q), (q, p)):
            if here < n_clamped:
                continue
            i = here - n_clamped
            A[i][i] = A[i][i] + g
            if there < n_clamped:
                b[i] = b[i] + g * V[there]
            else:
                A[i][there - n_clamped] = A[i][there - n_clamped] - g
    o = n - 1 - n_clamped
    A[o][o] = A[o][o] + beta
    b[o] = b[o] + beta * R(t)
    return V + solve(A, b)

def two_cut(n_clamped, edges, G, x, bias, t):
    P = settle(n_clamped, edges, [R(g) for g in G], x, bias, beta=R(0, 1), t=t)
    return P[-1].v, [((P[p] - P[q]) * (P[p] - P[q])).r / 2 for (p, q) in edges]

def adjoint(n_clamped, edges, G, x, bias, t):
    P = settle(n_clamped, edges, [R(g) for g in G], x, bias)
    v = [p.v for p in P]
    n = len(P); k = n - n_clamped
    A = [[R(0) for _ in range(k)] for _ in range(k)]
    for (p, q), g in zip(edges, G):
        for here, there in ((p, q), (q, p)):
            if here < n_clamped:
                continue
            i = here - n_clamped
            A[i][i] = A[i][i] + R(g)
            if there >= n_clamped:
                A[i][there - n_clamped] = A[i][there - n_clamped] - R(g)
    e = [R(0)] * k
    e[k - 1] = R(v[-1] - t)
    lam = [z.v for z in solve(A, e)]
    L = [Fr(0)] * n_clamped + lam
    return v[-1], [-(L[p] - L[q]) * (v[p] - v[q]) for (p, q) in edges]

def random_net(rng, n_in=3, n_hidden=3):
    clamped = n_in + 2
    free = n_hidden + 1
    n = clamped + free
    edges = [(a, b) for a in range(n) for b in range(a + 1, n) if b >= clamped]
    G = [rng.randint(1, 16) for _ in edges]
    return clamped, edges, G, [0, 10]

if __name__ == "__main__":
    rng = random.Random(20261212)
    total_edges = 0; differ = 0
    for trial in range(20):
        clamped, edges, G, bias = random_net(rng)
        x = [rng.randint(0, 10) for _ in range(3)]
        teacher = [rng.randint(1, 16) for _ in edges]
        t = settle(clamped, edges, [R(g) for g in teacher], x, bias)[-1].v
        o1, sig = two_cut(clamped, edges, G, x, bias, t)
        o2, grad = adjoint(clamped, edges, G, x, bias, t)
        for s, g in zip(sig, grad):
            total_edges += 1
            if s != g:
                differ += 1
    print(f"T1 rebuild: two-cut signal = adjoint gradient on {total_edges - differ}/{total_edges} edges (20 random nets)")
    # cross-check against grow's own net.two_cut on grow's own shape
    sys.path.insert(0, os.path.expanduser("~/workspace/james-repos/grow"))
    import net as grownet
    shape = grownet.Shape(3, 3)
    G = [rng.randint(1, 16) for _ in shape.edges]
    x = [rng.randint(0, 10) for _ in range(3)]
    t = grownet.settle(shape, [grownet.R(g) for g in G], x)[shape.out].v
    o_g, sig_g = grownet.two_cut(shape, G, x, t)
    o_m, sig_m = two_cut(shape.clamped, shape.edges, G, x, shape.bias, t)
    agree = o_g == o_m and sig_g == sig_m
    print(f"cross-check vs grow net.two_cut: output agree {o_g == o_m}, signals agree {sig_g == sig_m} ({len(sig_g)} edges)")
    print("rebuild: " + ("PASS" if differ == 0 and agree else "FAIL"))
