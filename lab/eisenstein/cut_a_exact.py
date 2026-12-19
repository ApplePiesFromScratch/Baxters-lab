"""Cut A: exact Eisenstein arithmetic. Density, kissing number, shells.
Plant (B4a): square lattice through the same code path."""
from fractions import Fraction
from decimal import Decimal, getcontext
import math

getcontext().prec = 40

def norm(a, b):  # N(a + b w), w = e^{2 pi i/3} = (-1+sqrt(-3))/2
    return a*a - a*b + b*b

def shell_counts(limit_norm=50):
    shells = {}
    R = int(math.isqrt(limit_norm)) + 2
    for a in range(-R, R+1):
        for b in range(-R, R+1):
            n = norm(a, b)
            if 0 < n <= limit_norm:
                shells.setdefault(n, []).append((a, b))
    return shells

def density_from_cell(basis_area_over_r2, circles_per_cell=1):
    # density = circles_per_cell * pi * r^2 / cell_area ; cell_area = basis_area_over_r2 * r^2
    return circles_per_cell * math.pi / basis_area_over_r2

def main():
    # Eisenstein lattice: basis vectors 1 and w scaled so nearest neighbours are 2r apart.
    # Primitive cell: rhombus with sides 2r, angle 60 deg -> area = (2r)^2 * sin60 = 4 r^2 * sqrt(3)/2 = 2 sqrt(3) r^2.
    # Exact: area / r^2 = 2*sqrt(3). Density = pi / (2 sqrt(3)).
    dens = density_from_cell(2*math.sqrt(3))
    exact = math.pi/(2*math.sqrt(3))
    print(f"Eisenstein density (cell path): {dens:.16f}")
    print(f"pi/(2 sqrt3)                  : {exact:.16f}")
    print(f"diff: {abs(dens-exact):.3e}  (bar: < 1e-15 rel -> {'PASS' if abs(dens-exact)/exact < 1e-15 else 'FAIL'})")
    # Decimal high precision cross-check
    pi_d = Decimal(str(math.pi))
    dens_d = pi_d / (2 * Decimal(3).sqrt())
    print(f"Decimal check: {dens_d}")

    shells = shell_counts(50)
    print("\nNorm shells (distance^2 in units of nearest-neighbour spacing):")
    for n in sorted(shells)[:10]:
        print(f"  N={n:3d}  count={len(shells[n]):3d}  members={shells[n][:6]}")
    kiss = len(shells[1])
    print(f"\nKissing number (N=1 shell): {kiss}  (bar: exactly 6 -> {'PASS' if kiss==6 else 'FAIL'})")
    print(f"N=3 shell count: {len(shells[3])}  (bar: 6 -> {'PASS' if len(shells[3])==6 else 'FAIL'})")
    # units of Z[w]: norm 1 elements = 6 roots of unity
    print(f"Units of Z[w] (norm-1 elements): {shells[1]}")

    # Plant B4a: square lattice through same path: cell (2r)^2 = 4 r^2
    sq = density_from_cell(4.0)
    print(f"\nPLANT square lattice density: {sq:.13f}  pi/4={math.pi/4:.13f}  "
          f"({'PASS' if abs(sq-math.pi/4)<5e-11 else 'FAIL'})")

    # Local-density price of Thue: Delaunay triangles of the triangular lattice
    # are equilateral, side 2r; area sqrt(3) r^2; three 60-degree sectors = half circle.
    # sector area / triangle area = (pi r^2 /2) / (sqrt(3) r^2) = pi/(2 sqrt3). Same number:
    # Thue's argument bounds EVERY Delaunay triangle's sector share by this value.
    tri = math.sqrt(3)
    print(f"\nDelaunay sector share: {(math.pi/2)/tri:.16f} (equals lattice density: "
          f"{abs((math.pi/2)/tri - exact) < 1e-15})")

if __name__ == "__main__":
    main()
