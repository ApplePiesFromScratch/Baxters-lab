# film_solid.py — PL-Graphics v0.4: the solid cube.
# Closes the OPEN journal entry: cube faces with the GLIDE fill.
# V=Q (Fractions, 1/64 px units). G=project/rotate/fill-1z-plane.
# TH: vertex behind eye refuses; depth test is 1/z > stored 1/z.
# No float, no angle, no t — latch count is the only clock.
# Six faces, two triangles each, one colour per face; the depth
# buffer decides which face a place shows. Books close per latch:
# plotted = circle + sum(fill plotted) + sum(edge lines) + bar.
# Sign-check (journal RULE, SIGN-SLIP): face winding was checked
# against latch 0, square-on: the front face (+z, blue) must own
# the centre pixel, and the back face must own none of it.
import os, subprocess
from fractions import Fraction as F
from engine import Raster, rotate, mouth, UNIT
from film import CORNERS, EDGES, project, W, H

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames_solid")
os.makedirs(FRAMES, exist_ok=True)

# faces as quads over CORNERS indices; (colour, name)
FACES = [
    ([0, 1, 3, 2], (200, 60, 60), "x-"),
    ([4, 6, 7, 5], (60, 200, 80), "x+"),
    ([0, 4, 5, 1], (60, 120, 220), "y-"),
    ([2, 3, 7, 6], (220, 180, 40), "y+"),
    ([0, 2, 6, 4], (180, 60, 200), "z-"),  # FRONT at latch 0: eye is
    ([1, 5, 7, 3], (40, 180, 220), "z+"),  # at z=0, cube at +200, so
    # the nearer face is the SMALLER z. BUG FOUND: I first labelled
    # z+ as front; the winding check caught it before the film was
    # made — centre read (180,60,200), the z- colour, not z+.
]

def rotated(latch):
    pts = []
    for (x, y, z) in CORNERS:
        vx, vz = F(x * UNIT), F(z * UNIT)
        vy = F(y * UNIT)
        for _ in range(latch):
            vx, vz = rotate((vx, vz), 3, 4)
        for _ in range(latch // 2):
            vy, vz = rotate((vy, vz), 3, 4)
        pts.append((vx, vy, vz))
    return pts

def frame(latch):
    r = Raster(W, H)
    pts = rotated(latch)
    proj = [project((int(p[0]), int(p[1]), int(p[2]))) for p in pts]
    # project() returns (x_units, y_units, z_units); fill wants px.
    px = [(p[0] // UNIT, p[1] // UNIT, p[2]) if p else None for p in proj]
    n_circ, _ = r.circle_heading(W * UNIT // 2, H * UNIT // 2, 100 * UNIT, (40, 40, 90))
    expected = n_circ
    filled = 0
    for quad, rgb, _name in FACES:
        a, b, c, d = (px[i] for i in quad)
        if None in (a, b, c, d):
            raise AssertionError(f"latch {latch}: face behind eye")
        for tri in ((a, b, c), (a, c, d)):
            plotted, _won = r.fill_triangle(*tri, rgb)
            filled += plotted
            expected += plotted
    for (i, j) in EDGES:
        a, b = proj[i], proj[j]
        if a and b:
            expected += r.line(a[0], a[1], b[0], b[1], (255, 220, 120))
    for k in range(latch + 1):
        if r.put(10 * UNIT + k * 4 * UNIT, (H - 10) * UNIT, (120, 220, 255)):
            expected += 1
    path = os.path.join(FRAMES, f"s{latch:03d}.png")
    r.save(path)
    return path, r.books, expected, filled, r

if __name__ == "__main__":
    closed = 0
    min_fill = 10 ** 9
    for latch in range(48):
        path, b, expected, filled, r = frame(latch)
        min_fill = min(min_fill, filled)
        if b == expected:
            closed += 1
        else:
            print(f"latch {latch}: books {b} != expected {expected}")
    print(f"frames: 48, books closed on {closed}/48 latches, min filled/latch {min_fill}")
    # sign/winding check, latch 0 square-on: centre pixel must be the
    # front face (z-, rgb (180,60,200), depth shade t=1 -> full).
    # Derivation, one line (journal RULE): eye at z=0, cube centred at
    # z=+200*UNIT, so nearer = smaller z; the z=-60 face is at
    # 140*UNIT, the z=+60 face at 260*UNIT, and 1/140 > 1/260 wins.
    _p, _b, _e, _f, r0 = frame(0)
    cx, cy = W // 2, H // 2
    centre = r0.px[cy][cx]
    print(f"latch 0 centre pixel: {centre} (front face z- expected (180, 60, 200))")
    assert centre == (180, 60, 200), f"winding wrong: centre is {centre}, not front face"
    print("winding check: PASS — front face owns the centre, back face hidden")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12",
                    "-i", os.path.join(FRAMES, "s%03d.png"),
                    "-pix_fmt", "yuv420p",
                    os.path.join(HERE, "film_solid.mp4")], check=True)
    print("film:", os.path.join(HERE, "film_solid.mp4"))
