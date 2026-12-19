"""Cut C: integral Apollonian gasket, exact integer curvatures via Descartes.
Density at generation g = sum_k c_k/k^2 over inner circles (outer radius 1),
c_k exact integer counts; density reported as exact Fraction per generation.
Centers via complex Descartes for rendering. (v2: counts-based exact sum;
v1 summed Fractions per circle and crawled — mechanism noted in report.)"""
import cmath, json, math, os
from collections import Counter
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
EIS = math.pi/(2*math.sqrt(3))

def descartes_k(k1,k2,k3):
    s = k1+k2+k3
    disc = k1*k2 + k2*k3 + k3*k1
    r = int(round(math.sqrt(disc)))
    assert r*r == disc, f"non-square discriminant {disc}"
    return s + 2*r

def descartes_z(k1,z1,k2,z2,k3,z3,k4):
    t = k1*z1 + k2*z2 + k3*z3
    disc = k1*k2*z1*z2 + k2*k3*z2*z3 + k3*k1*z3*z1
    sq = cmath.sqrt(disc)
    return (t + 2*sq)/k4, (t - 2*sq)/k4

circles = [(-1, 0j), (2, 0.5+0j), (2, -0.5+0j), (3, (2/3)*1j)]
seen = {(k, round(z.real,9), round(z.imag,9)) for k,z in circles}
counts = Counter({2:2, 3:1})

def density_exact():
    return sum(Fraction(c, k*k) for k, c in counts.items())

print(f"gen 0: circles={len(circles)} density={float(density_exact()):.12f}", flush=True)
frontier = [(0,1,2),(0,1,3),(0,2,3),(1,2,3)]
gen_data = [(0, len(circles), float(density_exact()))]
crossed = None
for g in range(1, 13):
    new_frontier = set()
    new_count = 0
    for i,j,l in frontier:
        (k1,z1),(k2,z2),(k3,z3) = circles[i], circles[j], circles[l]
        k4 = descartes_k(k1,k2,k3)
        za, zb = descartes_z(k1,z1,k2,z2,k3,z3,k4)
        z4 = None
        for zc in (za, zb):
            ok = True
            for k,z in ((k1,z1),(k2,z2),(k3,z3)):
                # signed radii: tangency distance = |rho4 + rho| (outer rho=-1)
                d = abs(zc-z)
                if abs(d - abs(1/k4 + 1/k)) >= 1e-6:
                    ok = False; break
            if ok and abs(zc) + 1/k4 <= 1 + 1e-9:
                # both roots can be tangent (one is the existing 4th circle);
                # take the first UNSEEN one
                if (k4, round(zc.real,9), round(zc.imag,9)) in seen:
                    continue
                z4 = zc; break
        if z4 is None: continue
        key = (k4, round(z4.real,9), round(z4.imag,9))
        seen.add(key)
        circles.append((k4, z4)); counts[k4] += 1; new_count += 1
        m = len(circles)-1
        new_frontier |= {(i,j,m),(i,l,m),(j,l,m)}
    frontier = sorted(new_frontier)
    dens = density_exact()
    gen_data.append((g, len(circles), float(dens)))
    print(f"gen {g:2d}: new={new_count:6d} total={len(circles):7d} density={float(dens):.12f}", flush=True)
    if crossed is None and float(dens) > EIS:
        crossed = g
print(f"\nEisenstein density: {EIS:.12f}")
print(f"B3: exceeds at generation {crossed} (bar <=12 -> "
      f"{'PASS' if crossed is not None and crossed<=12 else 'FAIL'})")
json.dump({"generations": gen_data, "crossed_at": crossed,
           "circles": [[k, z.real, z.imag] for k,z in circles]},
          open(os.path.join(HERE,"cut_c_results.json"),"w"))
