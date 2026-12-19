# film2.py — PL-Graphics v0.3: a learner that actually settles.
# A mini-grow, exact Fractions, in the lab's own graphics engine.
# Places and conductances, not weights. Two cuts, no backprop.
#
# The network: inputs clamped at 0 and 10, three free places, one
# output. Conductances are whole grains, start equal. Settling is a
# latch loop: each free place reads its neighbours' potentials through
# its conductances, and moves to where its books close (in = out).
# The nudge is a reading anchored at 0, beta = (0;1): the output is
# clamped toward its target in the second cut, and each conductance
# reads its signal from its own drop — the change in the drop between
# the two cuts, halved. No error is sent backwards anywhere.
# Then the conductances move by an anchored-ratio step, and the free
# cut settles again: the output has moved toward the target.
# A frame is a reading at a cut. The film is the settling.
from fractions import Fraction as F
import os, subprocess, sys
from engine import Raster, mouth, UNIT

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames2")
os.makedirs(FRAMES, exist_ok=True)
W, H = 320, 240

# edges: (a, b, conductance grains)
EDGES = [(0, 2, 16), (1, 2, 16), (2, 3, 16), (1, 3, 16),
         (3, 4, 16), (2, 4, 16), (4, 5, 16), (3, 5, 16)]
# places: (x_px, y_px); 0 and 1 are clamped inputs, 5 is the output
POS = [(40, 60), (40, 180), (130, 80), (130, 160), (210, 120), (280, 120)]
TARGET = F(7)

def settle(pot, clamped, edges, steps=60, pull=None):
    """Latch loop: free places move to where their books close.
    pull: {place: (weight, value)} — a conductance to a held value,
    used for the epsilon-beta cut that reads the rate strip.
    Returns (potentials, max residual inflow-outflow at the end)."""
    pot = list(pot)
    for i, v in clamped.items():
        pot[i] = v  # BUG FOUND: clamped places were only frozen, never set —
    # the nudge never happened and every signal read 0. A clamp is a
    # reading set at the cut, not a freeze of whatever was there.
    for _ in range(steps):
        new = list(pot)
        for i in range(len(pot)):
            if i in clamped:
                continue
            num = F(0); den = F(0)
            for (a, b, g) in edges:
                if a == i:
                    num += g * pot[b]; den += g
                elif b == i:
                    num += g * pot[a]; den += g
            if pull and i in pull:
                w, val = pull[i]
                num += w * val; den += w
            if den:
                # land on the 1/1024 grid, once, at the edge — otherwise
                # exact Fractions explode: denominators ran to 10^200
                new[i] = F(mouth(num / den * 1024), 1024)
        pot = new
    # residual: at each free place, inflow - outflow
    resid = F(0)
    for i in range(len(pot)):
        if i in clamped:
            continue
        flow = F(0)
        for (a, b, g) in edges:
            if a == i:
                flow += g * (pot[b] - pot[i])
            elif b == i:
                flow += g * (pot[a] - pot[i])
        resid = max(resid, abs(flow))
    return pot, resid

def draw(pot, edges, path, phase_col):
    r = Raster(W, H)
    for (a, b, g) in edges:
        x0, y0 = POS[a]; x1, y1 = POS[b]
        thick = max(1, g // 4)  # visible: g 10..22 -> 2..5 places wide
        for t in range(thick):
            r.line(x0*UNIT + t*UNIT//8, y0*UNIT, x1*UNIT + t*UNIT//8, y1*UNIT, phase_col)
    for i, (x, y) in enumerate(POS):
        col = (120, 220, 255) if i not in (0, 1) else (255, 200, 60)
        for dx in range(-16, 17):
            for dy in range(-16, 17):
                if dx*dx + dy*dy <= 256:
                    r.put(x*UNIT + dx*UNIT//8, y*UNIT + dy*UNIT//8, col)
    # output potential as a bar at the top: value is the reading.
    # The blue tick at 140 is the target (7 * 20): the bar should
    # walk toward it as the network learns.
    bar = mouth(pot[5] * 20)
    for x in range(bar):
        r.put(10*UNIT + x*UNIT, 10*UNIT, (255, 200, 60))
    for dy in range(-3, 4):
        r.put((10 + 140)*UNIT, 10*UNIT + dy*UNIT//8, (120, 220, 255))
    r.save(path)
    return r.books

if __name__ == "__main__":
    pot = [F(0), F(10), F(5), F(5), F(5), F(5)]
    frames = 0
    # Phase A: free settle
    for k in range(24):
        pot, resid = settle(pot, {0: F(0), 1: F(10)}, EDGES, steps=2)
        draw(pot, EDGES, os.path.join(FRAMES, f"g{frames:03d}.png"), (255, 200, 60))
        frames += 1
    pot_free, resid_free = settle(pot, {0: F(0), 1: F(10)}, EDGES, steps=60)
    print("free settle: output", pot_free[5], "residual", resid_free)
    # Phase B: nudged settle — output clamped toward target
    pot_n = list(pot_free)
    for k in range(24):
        pot_n, resid_n = settle(pot_n, {0: F(0), 1: F(10), 5: TARGET}, EDGES, steps=2)
        draw(pot_n, EDGES, os.path.join(FRAMES, f"g{frames:03d}.png"), (120, 220, 255))
        frames += 1
    pot_nudged, resid_nudged = settle(pot_n, {0: F(0), 1: F(10), 5: TARGET}, EDGES, steps=60)
    print("nudged settle: output", pot_nudged[5], "residual", resid_nudged)
    # signals, derived from grow/net.two_cut — not measured any more.
    # The rate strip is read exactly by grow's own reading arithmetic:
    # settle with beta = (0;1) anchored at 0 (net.R, net.solve), then
    # signal = (d*d).r / 2 = d.v * d.r for each edge's drop d.
    # Step: g_new = g - alpha * signal, alpha = L / sum(sig^2),
    # L = 1/2 (output - target)^2 — the anchored ratio from learn.py.
    # A still signal (norm 0) is THETA: no step. The minus sign is
    # gradient descent on the error, and T1 says this signal IS the
    # textbook gradient exactly (grow check: 0/5,200 edges differ).
    sys.path.insert(0, os.path.expanduser("~/workspace/james-repos/grow"))
    import net as grownet
    clamped_n = 2  # places 0, 1 clamped; 2..5 free, 5 is the output
    V = [grownet.R(v) for v in (F(0), F(10))]
    k = 4
    A = [[grownet.R(0) for _ in range(k)] for _ in range(k)]
    b = [grownet.R(0) for _ in range(k)]
    for (p, q, g) in EDGES:
        for here, there in ((p, q), (q, p)):
            if here < clamped_n:
                continue
            i = here - clamped_n
            A[i][i] = A[i][i] + grownet.R(g)
            if there < clamped_n:
                b[i] = b[i] + grownet.R(g) * V[there]
            else:
                A[i][there - clamped_n] = A[i][there - clamped_n] - grownet.R(g)
    o = 5 - clamped_n
    beta = grownet.R(0, 1)
    A[o][o] = A[o][o] + beta
    b[o] = b[o] + beta * grownet.R(TARGET)
    P = V + grownet.solve(A, b)
    edges2 = []
    sigs = []
    for (a, b, g) in EDGES:
        d = P[a] - P[b]
        sig = (d * d).r / 2
        sigs.append(sig)
        print(f"  edge {a}-{b}: drop {d}, signal {sig}")
    L = (pot_free[5] - TARGET) ** 2 / 2
    norm = sum(s * s for s in sigs)
    if norm == 0:
        print("  THETA: still signal, no step")
        edges2 = list(EDGES)
    else:
        alpha = L / norm
        print(f"  L {L}, alpha {alpha}")
        for (a, b, g), sig in zip(EDGES, sigs):
            g2 = g - mouth(alpha * sig)
            edges2.append((a, b, max(1, g2)))
            print(f"  edge {a}-{b}: g {g} -> {max(1, g2)}")
    # Phase C: free settle again, with learned conductances
    EDGES = edges2
    pot = list(pot_free)
    for k in range(24):
        pot, resid = settle(pot, {0: F(0), 1: F(10)}, EDGES, steps=2)
        draw(pot, EDGES, os.path.join(FRAMES, f"g{frames:03d}.png"), (255, 200, 60))
        frames += 1
    pot_learned, resid_learned = settle(pot, {0: F(0), 1: F(10)}, EDGES, steps=60)
    print("learned free settle: output", pot_learned[5], "target", TARGET,
          "residual", resid_learned)
    print("frames:", frames)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12",
                    "-i", os.path.join(FRAMES, "g%03d.png"),
                    "-pix_fmt", "yuv420p",
                    os.path.join(HERE, "film_learner.mp4")], check=True)
    print("film:", os.path.join(HERE, "film_learner.mp4"))
