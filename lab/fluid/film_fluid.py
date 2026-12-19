#!/usr/bin/env python3
"""film_fluid.py — watch the channel flow develop, latch by latch.
Renders the velocity reading at each place as colour (shade = speed,
hue = direction: east gold, west blue, still dark), using the graphics
engine. One frame every 25 latches, 60 frames = 1500 latches.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "graphics"))
from fractions import Fraction as F
from fluid import Fluid
from engine import Raster, UNIT

W, H = 40, 12
SCALE = 12  # px per lattice place
fl = Fluid(W, H, rho0=512)
os.makedirs("frames_fluid", exist_ok=True)
books = []
for frame in range(60):
    for _ in range(25):
        fl.latch(force=F(1, 4))
    r = Raster(W * SCALE, H * SCALE)
    n = 0
    for y in range(H):
        for x in range(W):
            ux, uy = fl.velocity(x, y)
            speed = float(ux * ux + uy * uy) ** 0.5
            # shade by speed, gold east / blue west
            t = min(1.0, speed / 0.15)
            if ux >= 0:
                rgb = (int(30 + 225 * t), int(20 + 180 * t), int(10 + 40 * t))
            else:
                rgb = (int(10 + 40 * t), int(20 + 80 * t), int(30 + 225 * t))
            for dy in range(SCALE):
                for dx in range(SCALE):
                    # BUG (first version): put() takes 1/64-unit coords,
                    # so pixel coords landed everything in a 7x2 px
                    # corner while books still counted 69,120 — the
                    # picture was empty and the books "closed". Same
                    # family as film v0.2. Scale by UNIT, and check
                    # coverage (distinct pixels), not just the count.
                    r.put((x * SCALE + dx) * UNIT, (y * SCALE + dy) * UNIT, rgb)
                    n += 1
    books.append(n)
    r.save(f"frames_fluid/f{frame:03d}.png")
    if frame % 10 == 0:
        print(f"frame {frame}: latch {(frame+1)*25}, mass {fl.total_mass()}, "
              f"centre u {float(fl.velocity(20, 6)[0]):.3f}")
print("books (places per frame):", books[0], "==", books[-1], "close:", all(b == books[0] for b in books))
print("mass:", fl.total_mass(), "start:", fl.total0)
# Coverage check: the picture must actually be full — count distinct
# colours in the last frame. A books-closed-but-empty picture is the
# exact failure mode of film v0.2, and the first version of this film.
from PIL import Image
im = Image.open("frames_fluid/f059.png")
print("distinct colours in last frame:", len(set(im.getdata())))
print("centre place px:", im.load()[20 * SCALE + 6, 6 * SCALE + 6])
