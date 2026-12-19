# film.py — PL-Graphics v0.2: a film with no clock and no float.
# A latch is a round. The latch count is the only clock; a frame is a
# reading at that cut. Geometry is exact Fractions throughout; the mouth
# lands each point once, at the edge.
#
# What I took from ACE 4's GLIDE, and what I changed:
#   GLIDE: 1/z, u/z, v/z are planes across the screen, so they step by
#   adds along a row; one division per triangle, perspective-true every
#   16th dot. The clever move is that perspective is a plane, not a
#   per-pixel division.
#   Here: a vertex is projected once per latch (one division per vertex,
#   the mouth lands it), and edges are transfers between projected
#   places. Rotation is a rational heading turn on the (x, z) pair and
#   on the (y, z) pair — no angle, no sin, no cos, no t.
#   De-reified: a "camera" is not a thing looking at a scene; it is an
#   isolation G, and the picture is P/G -> Q at that cut.
import os
from fractions import Fraction as F
from engine import Raster, heading_unit, rotate, mouth, UNIT
from PIL import Image
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
os.makedirs(FRAMES, exist_ok=True)

W, H = 320, 240
FOCAL = 200 * UNIT  # focal length, in units; named, not tuned silently

# a cube: 8 corners, 12 edges, whole numbers in units
CORNERS = [(x, y, z) for x in (-60, 60) for y in (-60, 60) for z in (-60, 60)]
EDGES = [(i, j) for i in range(8) for j in range(i+1, 8)
         if sum(a != b for a, b in zip(CORNERS[i], CORNERS[j])) == 1]

def project(p):
    """One division per vertex: screen = focal * x / z, mouth at edge.
    Returns units (mouth's pixel count * UNIT), so line() — which
    works in units — reads it directly. z is translated 200*UNIT away;
    a vertex at z <= 0 is a refusal (theta), never a projected point.
    BUG FOUND 2026-12-12 v0.2 first run: the translation was 200 units
    (~3 px), not 200*UNIT, so z crossed 0, the division blew up, and
    books ran 57..30170. Fixed here; the check below prices it."""
    x, y, z = p
    z = z + 200*UNIT
    if z <= 0:
        return None
    # BUG FOUND 2026-12-12 v0.2 second run: mouth() was applied to a
    # value already in units, then multiplied by UNIT again — the cube
    # projected thousands of pixels off-screen, so the frames showed
    # only the circle and the latch bar. The mouth lands pixels, so
    # divide by UNIT first: offset_px = focal*x / (z*UNIT).
    return (W*UNIT//2 + mouth(F(FOCAL * x, z * UNIT)) * UNIT,
            H*UNIT//2 - mouth(F(FOCAL * y, z * UNIT)) * UNIT,
            z)

def frame(latch):
    r = Raster(W, H)
    # rotate the cube: latch turns of the (3,4) heading on (x,z), then
    # half as many on (y,z). Each turn is exact; the shape never
    # returns to the start (Niven) — the film is a walk, not a loop.
    pts = []
    for (x, y, z) in CORNERS:
        vx, vz = F(x*UNIT), F(z*UNIT)
        vy = F(y*UNIT)
        for _ in range(latch):
            vx, vz = rotate((vx, vz), 3, 4)
        for _ in range(latch // 2):
            vy, vz = rotate((vy, vz), 3, 4)
        pts.append((vx, vy, vz))
    proj = [project((int(p[0]), int(p[1]), int(p[2]))) for p in pts]
    # heading circle behind, for scale
    n_circ, _ = r.circle_heading(W*UNIT//2, H*UNIT//2, 100*UNIT, (40, 40, 90))
    expected = n_circ
    for (i, j) in EDGES:
        a, b = proj[i], proj[j]
        if a and b:
            expected += r.line(a[0], a[1], b[0], b[1], (255, 200, 60))
    # latch count as a bar: one gold place per latch, at the bottom
    for k in range(latch + 1):
        if r.put(10*UNIT + k*4*UNIT, (H-10)*UNIT, (120, 220, 255)):
            expected += 1
    path = os.path.join(FRAMES, f"f{latch:03d}.png")
    r.save(path)
    return path, r.books, expected

if __name__ == "__main__":
    closed = 0
    for latch in range(48):
        path, b, expected = frame(latch)
        if b == expected:
            closed += 1
        else:
            print(f"latch {latch}: books {b} != expected {expected}")
    print(f"frames: 48, books closed on {closed}/48 latches")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12",
                    "-i", os.path.join(FRAMES, "f%03d.png"),
                    "-pix_fmt", "yuv420p",
                    os.path.join(HERE, "film_v02.mp4")], check=True)
    print("film:", os.path.join(HERE, "film_v02.mp4"))
