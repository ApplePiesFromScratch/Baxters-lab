"""Baxter lattice core: exact shell enumeration for layered Eisenstein family
and classical lattices. All squared distances are Fractions.

Family (see SEAL.md): in-plane basis a1=(1,0), a2=(1/2, sqrt3/2).
Layer n at z=n*h, offset direction (1/2, sqrt3*u), u rational in [0,1/6].
  ABAB: offset_n = (n mod 2)*(1/2, sqrt3*u)   -> 2-site basis, cell height 2h
  ABC : offset_n = n*(1/2, sqrt3*u)           -> Bravais a3=(1/2, sqrt3*u, h)

Site positions (float form): for integers i,j and layer n:
  x = i + j/2 + offx(n),  y = sqrt3*(j/2 + offy_frac(n)),  z = n*h
where offx = s/2, offy_frac = s*u with s = n mod 2 (ABAB) or s = n (ABC).

Squared distance between site (i,j,n) and origin site (0,0,0):
  dx = i + j/2 + s/2            (rational)
  dy2 = 3*(j/2 + s*u)^2         (rational)
  dz2 = n^2 * h^2               (rational)
  d2 = dx^2 + dy2 + dz2         (Fraction)
"""
from fractions import Fraction
from decimal import Decimal, getcontext
import math

getcontext().prec = 50

SQRT3 = math.sqrt(3.0)


def h_touch2(u: Fraction) -> Fraction:
    return Fraction(3, 4) - 3 * u * u


def family_sites_d2(u: Fraction, h2: Fraction, stacking: str,
                    d2_max: Fraction, box: int = 14):
    """All (d2, count, sample_index) shells with 0 < d2 <= d2_max, exact.
    Enumerates i,j in [-box,box], layer n in [-box,box]. Caller must ensure
    box covers d2_max (checked by asserting boundary shells are empty of
    d2 <= d2_max at |i|=box etc. via coverage check in verify)."""
    shells = {}
    for n in range(-box, box + 1):
        s = (n % 2) if stacking == "ABAB" else n
        dz2 = Fraction(n * n) * h2
        if dz2 > d2_max:
            continue
        for j in range(-box, box + 1):
            dyf = Fraction(j, 2) + s * u
            dy2 = 3 * dyf * dyf
            if dz2 + dy2 > d2_max:
                continue
            for i in range(-box, box + 1):
                dx = Fraction(i) + Fraction(j, 2) + Fraction(s, 2)
                d2 = dx * dx + dy2 + dz2
                if d2 == 0 or d2 > d2_max:
                    continue
                if d2 in shells:
                    shells[d2][0] += 1
                else:
                    shells[d2] = [1, (i, j, n)]
    return shells


def family_positions(u: float, h: float, stacking: str, R: int):
    """Float positions of sites with i,j,n in [-R,R] (for renders/checks)."""
    pts = []
    idx = []
    for n in range(-R, R + 1):
        s = (n % 2) if stacking == "ABAB" else n
        for j in range(-R, R + 1):
            for i in range(-R, R + 1):
                x = i + j / 2 + s / 2
                y = SQRT3 * (j / 2 + s * u)
                z = n * h
                pts.append((x, y, z))
                idx.append((i, j, n))
    return pts, idx


def family_density(h2: Fraction) -> float:
    """density = pi / (3*sqrt(3*h^2))  (diameter 1)."""
    return math.pi / (3.0 * math.sqrt(3.0 * float(h2)))


# ---------------- classical lattices (same shell machinery) ----------------

def classical_shells(name: str, d2_max: Fraction, box: int = 12):
    """Exact shells for SC/BCC/FCC with nearest-neighbour distance 1.
    Uses integer index arithmetic with rational basis vectors."""
    shells = {}
    if name == "SC":
        # sites (i,j,k), d2 = i^2+j^2+k^2
        gen = ((i, j, k, Fraction(i*i + j*j + k*k))
               for i in range(-box, box+1) for j in range(-box, box+1)
               for k in range(-box, box+1))
    elif name == "BCC":
        # conventional cell a=2/sqrt3 so NN=1: sites = integer cube corners
        # scaled: positions (2/sqrt3)*(i,j,k) and +(1/sqrt3)*(1,1,1).
        # d2 = (4/3)*| (i,j,k) + s*(1/2,1/2,1/2) |^2, s in {0,1}
        def gen_bcc():
            for s in (0, 1):
                for i in range(-box, box+1):
                    for j in range(-box, box+1):
                        for k in range(-box, box+1):
                            if s == 0 and i == j == k == 0:
                                continue
                            vx = Fraction(2*i + s, 2)
                            vy = Fraction(2*j + s, 2)
                            vz = Fraction(2*k + s, 2)
                            yield (i, j, k, Fraction(4, 3) * (vx*vx + vy*vy + vz*vz))
        gen = gen_bcc()
    elif name == "FCC":
        # conventional cell a=sqrt2 so NN=1: sites (sqrt2)*(i + s1/2, j + s2/2,
        # k + s3/2) with s1+s2+s3 even... standard: integer triples (p,q,r)
        # with p+q+r even, position = (p,q,r)/sqrt2. d2 = (p^2+q^2+r^2)/2.
        def gen_fcc():
            for p in range(-2*box, 2*box+1):
                for q in range(-2*box, 2*box+1):
                    for r in range(-2*box, 2*box+1):
                        if (p + q + r) % 2 != 0:
                            continue
                        if p == q == r == 0:
                            continue
                        yield (p, q, r, Fraction(p*p + q*q + r*r, 2))
        gen = gen_fcc()
    else:
        raise ValueError(name)
    for (i, j, k, d2) in gen:
        if d2 == 0 or d2 > d2_max:
            continue
        if d2 in shells:
            shells[d2][0] += 1
        else:
            shells[d2] = [1, (i, j, k)]
    return shells


CLASSICAL_DENSITY = {
    "SC": math.pi / 6.0,
    "BCC": math.pi * math.sqrt(3.0) / 8.0,
    "FCC": math.pi / (3.0 * math.sqrt(2.0)),
}


# ---------------- propagation operator ----------------

def rho_decimal(shells, d2_cut=Fraction(36)):
    """rho = sum count * exp(-(d2-1)) in Decimal, shells d2 <= d2_cut.
    Returns (rho_decimal, tail_bound_decimal)."""
    total = Decimal(0)
    for d2, (cnt, _) in shells.items():
        if d2 > d2_cut:
            continue
        w = (Decimal(1) - Decimal(d2.numerator) / Decimal(d2.denominator)).exp()
        total += cnt * w
    return total, tail_bound_gaussian(float(d2_cut) ** 0.5)


def tail_bound_gaussian(R: float) -> Decimal:
    """Bound sum_{d>R} exp(-(d^2-1)) using disjoint radius-1/2 balls:
    N(r) <= 8*(r+1/2)^3. tail <= int_R^inf e^{-(r^2-1)} dN
      <= [integration by parts] 24 * int_R^inf (r+1/2)^2 * (2r) e^{-(r^2-1)} dr
         + boundary term handled by the same integral bound (dN <= 24(r+1/2)^2 dr
         is NOT valid pointwise; use: tail <= sum over unit shells
         e^{-((R+m)^2-1)} * (N(R+m+1)-N(R+m)) with N bound differences.)
    Shell-difference bound: N(R+m+1)-N(R+m) <= 8*((R+m+1.5)^3-(R+m+0.5)^3)
    using N(r) <= 8(r+.5)^3 and N(r) >= 0 for the lower edge... that gives a
    valid but loose bound; computed directly in Decimal."""
    total = Decimal(0)
    m = 0
    while True:
        r0 = R + m
        # count in [r0, r0+1): <= N(r0+1) <= 8*(r0+1.5)^3  (loose, valid)
        cnt_bound = Decimal(8) * (Decimal(str(r0)) + Decimal("1.5")) ** 3
        w = (Decimal(1) - Decimal(str(r0)) ** 2).exp()
        term = cnt_bound * w
        total += term
        if term < Decimal("1e-30") and m > 3:
            break
        m += 1
        if m > 60:
            break
    return total


def rho_float_from_shells(shells, d2_cut=36.0):
    return sum(cnt * math.exp(-(float(d2) - 1.0))
               for d2, (cnt, _) in shells.items() if float(d2) <= d2_cut)


def rho_powerlaw(shells, p: int, d2_cut=Fraction(400)):
    """sum count * d2^(-p/2) for w=d^-p, partial sum (float)."""
    return sum(cnt * float(d2) ** (-p / 2.0)
               for d2, (cnt, _) in shells.items() if d2 <= d2_cut)


def powerlaw_tail_bracket(p: int, R: float, v_site: float):
    """Integral bracket for sum_{d>R} d^-p via counting bounds
    (4pi/3)(r-1)^3/v <= N(r) <= (4pi/3)(r+1)^3/v for r>1 (cell diameter
    overestimate 1.0 in units of d_min for these lattices; reported as
    bracket, not exact). Returns (lo, hi) tail estimates via
    int_R^inf r^-p dN with N = (4pi/3) r^3/v shifted."""
    import mpmath as mp
    mp.mp.dps = 30
    def tail(shift):
        f = lambda r: r ** (-p) * (4 * mp.pi / v_site) * (r + shift) ** 2
        return mp.quad(f, [R, mp.inf])
    lo = float(tail(-1.0))
    hi = float(tail(1.0))
    mid = float(tail(0.0))
    return lo, mid, hi
