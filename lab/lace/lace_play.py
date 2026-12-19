"""Play with LACE (James's slime mold): run the desk port, render evolution,
run the ablations the sketch itself proposes (NO_WALL, STRIDE 4096, bar sweep).
Books checked every frame: lit == 8192 + laid - forgot (mod 65536), popcount-counted.
V = 8192 dots lit/dark; G = step/lay/forget/turn-toward-open; theta = dark ahead = wall.
Falsifier: books open; NO_WALL forms lanes (coherence holds without theta).
"""
import sys
sys.path.insert(0, "/home/hatch/workspace/james-repos/grow/lace")
from lace import Lace
from fractions import Fraction

def books_ok(L):
    return L.popcount() == (8192 + L.laid - L.forgot) & 0xFFFF

def run(frames=300, lpf=6, **kw):
    L = Lace(**kw)
    snaps = {}
    for f in range(frames):
        for _ in range(lpf):
            L.latch()
        assert books_ok(L), f"books open at frame {f}"
        if f in (9, 49, 149, 299):
            snaps[f] = bytes(L.frame)
    return L, snaps

def render(frame, path, scale=4):
    from PIL import Image
    img = Image.new("L", (128 * scale, 64 * scale), 0)
    px = img.load()
    for y in range(64):
        for x in range(128):
            v = 255 if (frame[((y >> 3) << 7) + x] >> (y & 7)) & 1 else 0
            for dy in range(scale):
                for dx in range(scale):
                    px[x * scale + dx, y * scale + dy] = v
    img.save(path)

if __name__ == "__main__":
    L, snaps = run()
    for f, fr in snaps.items():
        render(fr, f"/home/hatch/workspace/Baxters-lab/lab/lace/lace_f{f+1}.png")
    coh = L.coherence()
    print(f"wall ON : lit={L.popcount()} coherence={coh} (~{float(coh):.3f}) laid={L.laid} forgot={L.forgot} books=PASS")
    L2, _ = run(wall=False)
    coh2 = L2.coherence()
    print(f"wall OFF: lit={L2.popcount()} coherence={coh2} (~{float(coh2):.3f}) laid={L2.laid} forgot={L2.forgot} books=PASS")
    print(f"ablation verdict: theta removed -> coherence {float(coh):.3f} -> {float(coh2):.3f} (haze = coherence near 1)")
    for bar in (0, 4, 7):
        Lb, _ = run(bar=bar)
        print(f"bar {bar}: lit={Lb.popcount()} coherence={float(Lb.coherence()):.3f}")
