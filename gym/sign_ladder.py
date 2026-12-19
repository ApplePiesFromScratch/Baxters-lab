#!/usr/bin/env python3
"""sign_ladder.py — sign-sensitive derivations under rising load.

V: exact Fraction systems. G: two independent routes (Cramer with
cofactor signs derived inline; Gaussian elimination). θ: routes must
agree exactly; disagreement = sign/route error, counted.
Load levels: matrix size and coefficient magnitude. Plant: a cofactor
sign flip must produce disagreement (caught), or the drill is blind.
"""
import random
from fractions import Fraction

def cramer(A, b, plant=False):
    n = len(A)
    def det(M, top=False):
        m = len(M)
        if m == 1:
            return M[0][0]
        if m == 2:
            return M[0][0]*M[1][1] - M[0][1]*M[1][0]
        # cofactor expansion along row 0; sign = (-1)^j derived, not remembered
        total = Fraction(0)
        for j in range(m):
            minor = [[M[i][k] for k in range(m) if k != j] for i in range(1, m)]
            sign = -1 if j % 2 else 1
            if plant and top and j == 1:
                sign = -sign  # planted sign flip
            total += sign * M[0][j] * det(minor)
        return total
    D = det(A, top=True)
    if D == 0:
        return None
    out = []
    for j in range(n):
        M = [row[:] for row in A]
        for i in range(n):
            M[i][j] = b[i]
        out.append(det(M) / D)
    return out

def gauss(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c] != 0), None)
        if p is None:
            return None
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f*y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]

def run_level(n, mag, trials=60, seed=1):
    rng = random.Random(seed * 1000 + n * 10 + mag)
    errs = 0
    done = 0
    for _ in range(trials):
        A = [[Fraction(rng.randint(-mag, mag)) for _ in range(n)] for _ in range(n)]
        x_true = [Fraction(rng.randint(-5, 5)) for _ in range(n)]
        b = [sum(A[i][j]*x_true[j] for j in range(n)) for i in range(n)]
        xc, xg = cramer(A, b), gauss(A, b)
        if xc is None:
            continue
        done += 1
        if xc != xg or xc != x_true:
            errs += 1
    return done, errs

def plant_caught():
    A = [[Fraction(2), Fraction(1), Fraction(0)],
         [Fraction(1), Fraction(3), Fraction(1)],
         [Fraction(0), Fraction(1), Fraction(2)]]
    b = [Fraction(1), Fraction(2), Fraction(3)]
    return cramer(A, b, plant=True) != gauss(A, b)

if __name__ == "__main__":
    for n, mag in [(2, 5), (3, 5), (3, 50), (3, 500)]:
        done, errs = run_level(n, mag)
        print(f"level n={n} mag={mag}: {done} systems, route errors {errs}")
    print("plant caught:", plant_caught())
