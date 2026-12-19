"""Cut D (play): headings on Eisenstein Z[w] vs Gaussian Z[i].
Enumerate lattice vectors with norm <= N, distinct directions (angles),
worst angular gap. Exact integer enumeration; angles float only for gaps."""
import math

def headings_eisenstein(N):
    angs = set()
    R = int(math.isqrt(N)) + 2
    w = complex(-0.5, math.sqrt(3)/2)
    for a in range(-R, R+1):
        for b in range(-R, R+1):
            n = a*a - a*b + b*b
            if 0 < n <= N:
                z = a + b*w
                angs.add(round(math.atan2(z.imag, z.real), 12))
    return sorted(angs)

def headings_gaussian(N):
    angs = set()
    R = int(math.isqrt(N)) + 2
    for a in range(-R, R+1):
        for b in range(-R, R+1):
            n = a*a + b*b
            if 0 < n <= N:
                angs.add(round(math.atan2(b, a), 12))
    return sorted(angs)

def worst_gap(angs):
    gaps = [angs[i+1]-angs[i] for i in range(len(angs)-1)]
    gaps.append(angs[0] + 2*math.pi - angs[-1])
    return max(gaps)

for N in (10, 25, 50, 100, 200):
    e = headings_eisenstein(N); g = headings_gaussian(N)
    print(f"N<={N:4d}: Eisenstein headings={len(e):4d} worst_gap={math.degrees(worst_gap(e)):7.3f} deg | "
          f"Gaussian headings={len(g):4d} worst_gap={math.degrees(worst_gap(g)):7.3f} deg")

# unit counts
print("\nUnits: Z[w] has 6 (norm-1 shell, Cut A); Z[i] has 4.")
# multiplicative norm check on Z[w]
def mul(x, y):
    (a,b),(c,d) = x,y
    # w^2 = -1 - w  (since w^2+w+1=0)
    return (a*c - b*d, a*d + b*c - b*d)
def norm(x): a,b = x; return a*a - a*b + b*b
ok = all(norm(mul(x,y)) == norm(x)*norm(y)
         for x in [(2,1),(3,-1),(1,2)] for y in [(1,1),(2,-1),(0,3)])
print(f"Norm multiplicative on samples: {ok}")
