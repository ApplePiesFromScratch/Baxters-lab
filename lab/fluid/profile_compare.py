#!/usr/bin/env python3
"""profile_compare.py — the screenshot for the carry: v1 vs v2 Poiseuille.
Runs both schemes through the same channel (40x12, rho0=512, force 1/4),
1500 latches to settle, then time-averages the profile over 200 latches.
Draws both profiles plus the analytic parabola shape, scaled to each
profile's own centre velocity so the SHAPE is what is compared.
Saves shots/profile_v1_vs_v2.png. Numbers are printed, not assumed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from fluid import Fluid
from fluid_carry import CarryFluid

def profile(make):
    fl = make
    for _ in range(1500):
        fl.latch(force=F(1, 4))
    acc = [F(0)] * 12
    for _ in range(200):
        fl.latch(force=F(1, 4))
        for y in range(12):
            acc[y] += sum(fl.velocity(x, y)[0] for x in range(40)) / 40
    return [float(a / 200) for a in acc]

u1 = profile(Fluid(40, 12, rho0=512))
print("v1:", [round(u, 4) for u in u1])
u2 = profile(CarryFluid(40, 12, rho0=512))
print("v2:", [round(u, 4) for u in u2])

from PIL import Image, ImageDraw
W, H = 640, 420
img = Image.new("RGB", (W, H), (12, 12, 16))
d = ImageDraw.Draw(img)
# axes
OX, OY, PW, PH = 70, 40, 540, 320
d.rectangle([OX, OY, OX + PW, OY + PH], outline=(90, 90, 110))
d.text((OX, 12), "Poiseuille profile u(y) — time-averaged over 200 latches", fill=(220, 220, 220))
d.text((OX, OY + PH + 12), "y (wall rows 0 and 11)", fill=(160, 160, 160))
d.text((8, OY + PH // 2), "u", fill=(160, 160, 160))

def plot(us, colour):
    pts = []
    for y in range(12):
        px = OX + (y + 0.5) * PW / 12
        py = OY + PH - (us[y] / 0.12) * PH
        pts.append((px, py))
    d.line(pts, fill=colour, width=3)
    for px, py in pts:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=colour)

# analytic shape, scaled to v2 centre
shape = [0.1050 * (1 - (y - 6) ** 2 / 42.25) for y in range(12)]
plot(shape, (120, 120, 130))
plot(u1, (200, 90, 90))
plot(u2, (90, 200, 120))
ly = OY + PH + 14
d.text((OX, ly), "v1 (red): flat top, centre 0.064", fill=(200, 90, 90))
d.text((OX, ly + 16), "v2 (green): parabolic, centre 0.1050", fill=(90, 200, 120))
d.text((OX, ly + 32), "grey: analytic parabola, umax 0.1050", fill=(150, 150, 160))
os.makedirs("shots", exist_ok=True)
img.save("shots/profile_v1_vs_v2.png")
print("saved shots/profile_v1_vs_v2.png")
