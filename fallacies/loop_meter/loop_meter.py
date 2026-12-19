"""Loop Meter: prices the resistors in James's 8-step loop posters.

Model sealed in SEAL.md (2026-12-17). Exact rationals on a declared
grid (denominator <= 10000, snapped each latch); float twin in the check.
"""
from fractions import Fraction as F

DELTAS = [F(1, 10), F(1, 5), F(-1, 10), F(0), F(3, 20), F(-1, 5), F(1, 10), F(0)]
GRID = 10000


def clamp(x):
    return max(F(0), min(F(1), x))


def snap(x):
    return clamp(x).limit_denominator(GRID)


def context_op(r, h, cw=F(4, 5), c=F(1), target=None):
    """R4: restored context pulls the reading toward the true cause h."""
    if target is None:
        target = h
    return snap(r - cw * c * (r - target))


def gap_contrib(s, b, g=F(1, 2), decorative=False):
    """R2: gap-fill reads ambiguity u=4s(1-s) of a real signal.
    Decorative plant reads b only (premise-unused)."""
    u = b if decorative else 4 * s * (1 - s)
    return g * u


def run(h=F(1, 10), f=F(1, 2), g=F(1, 2), cw=F(4, 5), c=F(0), freeze=True,
        tol=F(0), p=F(1, 2), attr=F(3, 5), proof_correct=False, b0=F(3, 10),
        cycles=16, ctx_target=None, s_boost=F(0), deltas=None,
        benign_tail=0):
    """Single loop. Returns dict; cycles=0 is a THETA refusal (no reading)."""
    if cycles == 0:
        return {"reading": None, "refusal": "THETA-empty-run", "latches": 0}
    if deltas is None:
        deltas = DELTAS
    b = b0
    L = b0
    d = F(0)
    hist = [b]
    total_a = F(0)
    latches = 0
    for t in range(cycles):
        delta = F(-1, 5) if (benign_tail and t >= cycles - benign_tail) else deltas[t % len(deltas)]
        d_ev = F(0) if proof_correct else d
        s = clamp(h + delta + s_boost + attr * d_ev)
        r = s + f * (b - s)                                   # R1 filter
        r = r + gap_contrib(s, b, g) * (1 - r)                # R2 gap-fill
        r = context_op(r, h, cw, c, ctx_target)               # R4 context
        L = max(L, r) if freeze else max(r, L * F(4, 5))      # R5 freeze
        hurt = max(F(0), L - tol) * F(3, 4)                   # R6 ideal gap
        a = p * hurt                                          # R7 punish
        total_a += a
        d = snap(d * F(19, 20) + a * (1 - d))
        b = snap(b + F(1, 2) * (r - b))                       # belief reads reading
        assert F(0) <= b <= 1 and F(0) <= d <= 1 and F(0) <= L <= 1, "books: state left [0,1]"
        latches += 1
        hist.append(b)
    return {"reading": b, "d": d, "L": L, "hist": hist,
            "total_a": total_a, "latches": latches}


def cycles_to(threshold=F(3, 5), **kw):
    out = run(**kw)
    if out["reading"] is None:
        return None
    for i, b in enumerate(out["hist"]):
        if b >= threshold:
            return i
    return None


def coupled(break_a=False, break_b=False, coupling=F(3, 5), cycles=16):
    """Alex/Sam cut: each person's signal carries the shared distance;
    a breaker excludes only their own contribution from evidence."""
    A = [F(3, 10), F(3, 10), F(0)]
    B = [F(3, 10), F(3, 10), F(0)]
    ca = cb = None

    def step(me, other_d, brk, t):
        b, L, down = me
        d_ev = other_d if brk else down + other_d
        s = clamp(F(1, 10) + DELTAS[t % len(DELTAS)] + coupling * d_ev)
        f = F(0) if brk else F(1, 2)
        c = F(1) if brk else F(0)
        r = s + f * (b - s)
        r = r + gap_contrib(s, b) * (1 - r)
        r = context_op(r, F(1, 10), F(4, 5), c)
        L = max(L, r)
        a = F(1, 2) * L * F(3, 4)
        down = snap(down * F(19, 20) + a * (1 - down - other_d))
        b = snap(b + F(1, 2) * (r - b))
        assert F(0) <= b <= 1 and F(0) <= down <= 1
        return [b, L, down]

    for t in range(cycles):
        A2 = step(A, B[2], break_a, t)
        B2 = step(B, A[2], break_b, t)
        A, B = A2, B2
        if ca is None and A[0] >= F(3, 5):
            ca = t + 1
        if cb is None and B[0] >= F(3, 5):
            cb = t + 1
    return {"a": A[0], "b": B[0], "cycles_a": ca, "cycles_b": cb}
