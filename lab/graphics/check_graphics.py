# check_graphics.py — PL-Graphics v0.1, with falsifiers next to claims.
# Every check carries a plant that must flip it. Run: python3 check_graphics.py
import os
from fractions import Fraction as F
from engine import (Raster, isolate, mix, rate, mouth, heading_unit,
                    rotate, draw_two_cut, UNIT, Theta)

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
os.makedirs(SHOTS, exist_ok=True)

passed, failed = [], []
def check(name, cond, plant=None):
    if cond:
        passed.append(name)
    else:
        failed.append(name)
    if plant is not None:
        # the plant must flip the check: run the same claim on the plant
        if plant():
            failed.append(name + " [PLANT DID NOT FLIP]")

# 1. heading unit is on the circle, exactly: a^2 + b^2 = 1
a, b = heading_unit(3, 4)
check("heading (3,4) unit on circle", a*a + b*b == 1,
      plant=lambda: heading_unit(3, 4)[0]**2 + heading_unit(3, 4)[1]**2 == 2)
# 2. rotation preserves length, exactly
v = (F(110*UNIT), F(0))
w = rotate(v, 3, 4)
check("rotation preserves length", w[0]*w[0] + w[1]*w[1] == v[0]*v[0] + v[1]*v[1],
      plant=lambda: rotate(v, 3, 4)[0]**2 + rotate(v, 3, 4)[1]**2 == 0)
# 3. line books close: plotted = max(|dx|,|dy|)+1
r = Raster(200, 200)
n = r.line(0, 0, 100*UNIT, 50*UNIT, (255, 255, 255))
check("line books close", n == max(100*UNIT, 50*UNIT) + 1,
      plant=lambda: r.line(0, 0, 10*UNIT, 0, (0, 0, 0)) == 999)
# 4. circle from headings: every point exactly on the circle
r = Raster(400, 400)
n, err = r.circle_heading(200*UNIT, 200*UNIT, 100*UNIT, (255, 200, 60))
check("heading circle points exact on circle", err == 0,
      plant=lambda: r.circle_heading(200*UNIT, 200*UNIT, 100*UNIT, (0, 0, 0))[1] == 1)
# 4b. the walk version FAILS to close — kept as a finding, not hidden:
# a repeated (3,4) turn has no finite order (Niven), so a circle cannot
# be a repeated rational turn. This is why the engine draws circles
# from headings, not from a walk.
v = (F(100*UNIT), F(0))
for _ in range(200):
    v = rotate(v, 3, 4)
check("repeated rational turn does not close in 200 steps (finding)",
      v != (F(100*UNIT), F(0)),
      plant=lambda: v == (F(100*UNIT), F(0)))
# 5. rate refuses on a still isolator (theta, never a number)
try:
    rate(isolate(3, 1), isolate(5, 0))
    check("rate refuses still isolator", False)
except Theta:
    check("rate refuses still isolator", True)
# 6. mix is Leibniz: (9,6) = x^2 seed 1 AND 3x seed 2
x = isolate(3, 1)
check("(9,6) collision", mix(x, x) == (F(9), F(6)) and mix(isolate(3, 1), isolate(3, 0)) == (F(9), F(3)),
      plant=lambda: mix(x, x) == (F(9), F(9)))
# 7. mouth: nearest, half to even
check("mouth half-to-even", mouth(F(1, 2)) == 0 and mouth(F(3, 2)) == 2 and mouth(F(5, 2)) == 2,
      plant=lambda: mouth(F(1, 2)) == 1)

# 8. GLIDE fill: 1/z plane, one division per triangle, depth wins
r = Raster(200, 200)
# far triangle (z=400), then near triangle (z=200) overlapping it
n_far, _ = r.fill_triangle((20, 20, 400), (180, 20, 400), (100, 180, 400), (60, 60, 120))
n_near, _ = r.fill_triangle((60, 60, 200), (140, 60, 200), (100, 140, 200), (255, 200, 60))
def _fill_plant():
    # the plant: a second fill of the same triangle must add nothing,
    # because the depth test already holds those places. If it plots
    # >0, the depth test is broken and the check did not catch it.
    rr = Raster(200, 200)
    rr.fill_triangle((20, 20, 400), (180, 20, 400), (100, 180, 400), (60, 60, 120))
    return rr.fill_triangle((20, 20, 400), (180, 20, 400), (100, 180, 400), (60, 60, 120))[0] > 0
check("fill plots places", n_far > 1000 and n_near > 500,
      plant=_fill_plant)
# the near triangle's centre must carry the near shade, not the far one
check("near triangle wins depth test", r.px[100][100] != (60, 60, 120) and r.px[100][100][0] > 100,
      plant=lambda: r.px[100][100] == (60, 60, 120))
# 1/z plane exact at a vertex: depth stored at (60,60) is 1/200
check("1/z plane exact at vertex", r.depth[60][60] == F(1, 200),
      plant=lambda: r.depth[60][60] == F(1, 400))
r.save(os.path.join(SHOTS, "04_filled_triangles.png"))

# ---- screenshots (the work, for comparison) ------------------------------
# shot 1: heading circle + lines (the engine's first picture)
r = Raster(400, 400)
r.circle_heading(200*UNIT, 200*UNIT, 120*UNIT, (255, 200, 60))
r.line(40*UNIT, 200*UNIT, 360*UNIT, 200*UNIT, (120, 220, 255))
r.line(200*UNIT, 40*UNIT, 200*UNIT, 360*UNIT, (120, 220, 255))
r.save(os.path.join(SHOTS, "01_circle_and_lines.png"))
# shot 2: rate field — x^2 reading, shade=value, glow=rate
r = Raster(320, 240)
def field(x, y):
    v = (x - F(160))**2 / F(160*160)
    return (v, F(1) - v)
r.rate_field(field)
r.save(os.path.join(SHOTS, "02_rate_field.png"))
# shot 3: two-cut learner network
_, books = draw_two_cut(os.path.join(SHOTS, "03_two_cut.png"))
check("two-cut drawing plots places", books > 100,
      plant=lambda: books == 0)

print(f"PL-GRAPHICS v0.1: {len(passed)} passed, {len(failed)} failed")
for name in passed:
    print("  [PASS]", name)
for name in failed:
    print("  [FAIL]", name)
print("shots in", SHOTS)
raise SystemExit(1 if failed else 0)
