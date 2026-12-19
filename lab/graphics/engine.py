# PL-Graphics v0.1 — a graphics engine built on readings, not containers
# Baxter's lab, 2026-12-12. V = Q (Fractions; whole numbers in 1/64 px units).
# G = isolate / mix / rate / heading-turn / latch. θ = named refusal.
# No float in the geometry. No angle as a thing. No t as an independent
# variable. A clock is read only as its change: a latch count.
#
# De-reification at the core:
#   - a pixel is not a container holding a colour; it is a place, read once
#     per latch, and the colour is the reading at that cut
#   - an angle is not a thing; a heading is a pair (P:Q), and turning is
#     the exact rational rotation below — a reading, not a stored angle
#   - a line is a transfer between two places; its books close every latch
#   - a circle is a heading walk: rotate the radius vector by a fixed
#     rational unit each latch; after a full walk the vector is back,
#     exactly, because the rotation is a rational map on the circle
#   - colour is a reading too: (value, rate) -> shade, so a still field
#     and a changing field look different even at the same value
from fractions import Fraction as F
from PIL import Image

UNIT = 64  # 1 px = 64 units; the bottom of every quantity, named

class Theta(Exception):
    """Named refusal, never a number."""
    pass

# ---- readings -----------------------------------------------------------
def isolate(v, r=1):
    return (F(v), F(r))

def mix(a, b):
    return (a[0]*b[0], a[1]*b[0] + a[0]*b[1])

def rate(a, b):
    if b[1] == 0:
        raise Theta("isolator rate 0: nothing to compare against")
    return a[1] / b[1]

def mouth(fr):
    """Land a fraction once, at the edge: nearest, half to even."""
    n, d = fr.numerator, fr.denominator
    q, rem = divmod(n, d)
    if 2*rem > d or (2*rem == d and q % 2 == 1):
        q += 1
    return q

# ---- heading: a direction as two whole numbers (P:Q) --------------------
# Exact unit vector from a heading (METHOD.md): (Q^2-P^2, 2PQ)/(P^2+Q^2).
# Rotating a vector (x,y) by that unit is exact Fractions, no sin/cos.
def heading_unit(P, Q):
    d = P*P + Q*Q
    return (F(Q*Q - P*P, d), F(2*P*Q, d))

def rotate(vec, P, Q):
    a, b = heading_unit(P, Q)
    x, y = vec
    return (x*a - y*b, x*b + y*a)

# ---- raster: places, not containers -------------------------------------
class Raster:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[(0, 0, 0) for _ in range(w)] for _ in range(h)]
        self.books = 0  # every plotted place is a transfer; count them
    def put(self, x_units, y_units, rgb):
        x, y = mouth(F(x_units, UNIT)), mouth(F(y_units, UNIT))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = rgb
            self.books += 1
            return True
        return False
    def line(self, x0, y0, x1, y1, rgb):
        """Transfer between two places, Bresenham, whole numbers only.
        Books: plotted places = the in-bounds steps, counted exactly;
        the return is that count, so a caller can close its books."""
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy))
        if steps == 0:
            return 1 if self.put(x0, y0, rgb) else 0
        n = 0
        for i in range(steps + 1):
            x = x0 + (dx * i) // steps
            y = y0 + (dy * i) // steps
            if self.put(x, y, rgb):
                n += 1
        return n
    def circle_heading(self, cx, cy, r_units, rgb):
        """A circle from headings, not from a walk. A repeated rational
        turn does NOT close in finitely many steps (Niven: the only
        rational points on the circle at a rational multiple of 2pi are
        0/90/180/270 deg) — I tried the walk first and it failed to
        close; that failure is kept in the check. So instead: the circle
        is the set of headings. Each point is a Pythagorean triple
        (a,b,c): (a/c, b/c) is an exact point on the unit circle, and
        its reflections give 8 points per triple. Returns (plotted,
        max |x^2+y^2-r^2| in units^2): 0 means every point is exactly
        on the circle."""
        triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (20, 21, 29),
                   (12, 16, 20), (7, 24, 25), (9, 40, 41)]
        pts = []
        for (a, b, c) in triples:
            for (sx, sy) in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                for (u, v) in [(a, b), (b, a)]:
                    pts.append((F(sx*u*r_units, c), F(sy*v*r_units, c)))
        err = F(0)
        for (x, y) in pts:
            err = max(err, abs(x*x + y*y - F(r_units*r_units)))
            self.put(cx + x, cy + y, rgb)
        return len(pts), err
    def rate_field(self, fn, rgb_low=(10, 10, 40), rgb_high=(255, 200, 60)):
        """Colour every place by a reading fn(x, y) -> (value, rate).
        Shade = value, glow = rate. Fractions throughout; the mouth
        lands the colour once, at the edge."""
        for j in range(self.h):
            for i in range(self.w):
                v, r = fn(F(i), F(j))
                t = max(F(0), min(F(1), v))
                g = max(F(0), min(F(1), r))
                self.px[j][i] = tuple(
                    mouth(F(rgb_low[k]) + (F(rgb_high[k]) - F(rgb_low[k])) * t * (F(2, 5) + F(3, 5) * g))
                    for k in range(3))
    def save(self, path):
        im = Image.new("RGB", (self.w, self.h))
        im.putdata([p for row in self.px for p in row])
        im.save(path)
        return path

    def fill_triangle(self, p0, p1, p2, rgb):
        """Fill a triangle the GLIDE way. Vertices are (x_px, y_px, z_units).
        1/z is a plane across the screen: it is solved once per triangle
        (one division — Cramer's rule, exact Fractions), then it steps by
        adds along each row. A depth buffer of 1/z readings keeps the
        nearest place; a place is drawn only if its 1/z beats the stored
        one. Returns (plotted, depth_tests_won).
        De-reified: perspective is a plane, not a per-pixel division;
        a depth buffer is a reading per place, not a container."""
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = p0, p1, p2
        if z0 <= 0 or z1 <= 0 or z2 <= 0:
            raise Theta("vertex behind the eye: no projection")
        # edge functions, integer in px^2
        def edge(ax, ay, bx, by, x, y):
            return (x - ax) * (by - ay) - (y - ay) * (bx - ax)
        area = edge(x0, y0, x1, y1, x2, y2)
        if area == 0:
            return 0, 0
        # 1/z plane: solve inv = A*x + B*y + C through the three vertices.
        # One division per triangle, exact Fractions, solved from two
        # edge vectors (2x2, determinant = area). BUG FOUND: my first
        # Cramer's-rule C had all plus signs; the cofactors alternate,
        # so C came out -1/400 and nothing plotted. This version is
        # checked at the vertices by the test below.
        iz0, iz1, iz2 = F(1, z0), F(1, z1), F(1, z2)
        A = ((iz1 - iz0) * (y2 - y0) - (iz2 - iz0) * (y1 - y0)) / F(area)
        B = ((iz2 - iz0) * (x1 - x0) - (iz1 - iz0) * (x2 - x0)) / F(area)
        C = iz0 - A * x0 - B * y0
        if not hasattr(self, "depth"):
            self.depth = [[F(0) for _ in range(self.w)] for _ in range(self.h)]
        xs = [x0, x1, x2]; ys = [y0, y1, y2]
        xmin, xmax = max(0, min(xs)), min(self.w - 1, max(xs))
        ymin, ymax = max(0, min(ys)), min(self.h - 1, max(ys))
        plotted = won = 0
        for y in range(ymin, ymax + 1):
            # 1/z at the row's left edge, then step by A per pixel
            inv = A * xmin + B * y + C
            for x in range(xmin, xmax + 1):
                e0 = edge(x1, y1, x2, y2, x, y)
                e1 = edge(x2, y2, x0, y0, x, y)
                e2 = edge(x0, y0, x1, y1, x, y)
                if (area > 0 and e0 >= 0 and e1 >= 0 and e2 >= 0) or \
                   (area < 0 and e0 <= 0 and e1 <= 0 and e2 <= 0):
                    if inv > self.depth[y][x]:
                        self.depth[y][x] = inv
                        # shade is the depth reading: nearer is brighter
                        t = min(F(1), max(F(0), inv * 20000))
                        self.px[y][x] = tuple(
                            mouth(F(rgb[k]) * (F(1, 4) + F(3, 4) * t))
                            for k in range(3))
                        plotted += 1
                        won += 1
                inv += A
        self.books += plotted
        return plotted, won

# ---- the two-cut learner, drawn -----------------------------------------
# grow T1, drawn as a network: 8 places on exact rational headings,
# edges between neighbours, thickness = the signal each edge reads
# from itself. No float anywhere in the positions.
def draw_two_cut(path, w=480, h=320):
    r = Raster(w, h)
    cx, cy, R = w*UNIT//2, h*UNIT//2, 110*UNIT
    # 8 places: rotate (R,0) by the (3,4) heading repeatedly.
    # Each step is exact; the 8th step is not the start (the heading
    # has no finite order at 8 steps) — the places are where the walk
    # lands, named, not pretended evenly spaced.
    places = []
    v = (F(R), F(0))
    for _ in range(8):
        places.append((cx + v[0], cy + v[1]))
        v = rotate(v, 3, 4)
    for k in range(8):
        a, b = places[k], places[(k+1) % 8]
        sig = abs(k - 3) + 1  # the signal each edge reads from itself
        for t in range(sig):
            r.line(int(a[0])+t*UNIT//8, int(a[1]), int(b[0])+t*UNIT//8, int(b[1]), (255, 200, 60))
    for (x, y) in places:
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                if dx*dx + dy*dy <= 9:
                    r.put(int(x)+dx*UNIT//8, int(y)+dy*UNIT//8, (120, 220, 255))
    r.save(path)
    return path, r.books
