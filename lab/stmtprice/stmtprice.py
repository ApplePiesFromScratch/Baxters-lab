#!/usr/bin/env python3
"""StmtPrice (Python mirror): price the step from grid agreement to statement identity.

V = integer inputs (unbounded Z, or a named finite cut). G = evaluate both predicates,
    search for a splitting witness, and only then tier the pair. θ = grid agreement on an
    unbounded V is refused as identity (THETA); identity is FORCED-on-cut only when V is
    finite and both directions were exhausted, or REFUSED with a named witness.

This mirrors StmtPrice.lean: there, equiv_graph_reading proves both implications axiom-free
and plant_not_equiv refuses P=(a*a=a) vs Q=(a=a) after they agree on the whole grid {0,1}.
Here the same discipline runs over executable predicates. A reading (agreement rate on a
grid) is never silently promoted to a claim (the statements are one)."""
from fractions import Fraction

def price_pair(p, q, grid, search, finite_V=None):
    """Return a price record for the pair (p, q).

    grid: inputs already tested. search: wider inputs hunted for a witness.
    finite_V: if the whole of V is this list, exhausting it prices identity FORCED-on-cut.
    """
    agree_grid = all(p(x) == q(x) for x in grid)
    rate = Fraction(sum(1 for x in grid if p(x) == q(x)), len(grid)) if grid else None
    witness = None
    for x in search:
        if p(x) != q(x):
            witness = x
            break
    if witness is not None:
        tier = "REFUSED-not-equivalent"
    elif finite_V is not None and all(p(x) == q(x) for x in finite_V):
        tier = "FORCED-on-cut"
    else:
        tier = "THETA-grid-agreement-only"
    return {"agree_grid": agree_grid, "rate": rate, "witness": witness, "tier": tier,
            "grid_n": len(grid), "searched_n": len(search)}

def broken_price_pair(p, q, grid, search, finite_V=None):
    """PLANT: the conflation itself — declares identity from grid agreement alone."""
    r = price_pair(p, q, grid, search, finite_V)
    if r["agree_grid"]:
        r = dict(r, tier="FORCED-on-cut", witness=None)
    return r

if __name__ == "__main__":
    P = lambda a: a * a == a
    Q = lambda a: a == a
    print("plant P vs Q:", price_pair(P, Q, [0, 1], range(-50, 51)))
    D1 = lambda a: a + a == 2 * a
    D2 = lambda a: 2 * a == a + a
    print("doubling pair, unbounded V:", price_pair(D1, D2, range(-5, 6), range(-500, 501)))
    print("doubling pair, finite V=Z/7-style cut:", price_pair(D1, D2, range(7), range(7), finite_V=list(range(7))))
