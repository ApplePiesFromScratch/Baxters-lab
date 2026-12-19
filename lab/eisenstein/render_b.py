import json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(HERE, "cut_b_results.json")))

def mec(P):
    import sys; sys.path.insert(0, HERE)
    from checker import mec_bruteforce
    return mec_bruteforce(np.array(P))

# side-by-side n=10
d = res["10"]
fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
for ax, (key, title) in zip(axes, [("lattice_positions", f"lattice truncation  R = {d['lattice_R']:.4f}"),
                                   ("positions", f"optimizer winner  R = {d['opt_R']:.4f}  (published optimum)")]):
    P = np.array(d[key]); c, r = mec(P)
    ax.add_patch(Circle(c, r+1, fill=False, lw=2, color="black"))
    for p in P:
        ax.add_patch(Circle(p, 1.0, fill=True, alpha=0.35, color="#2563eb"))
        ax.add_patch(Circle(p, 1.0, fill=False, lw=1.1, color="#1e3a8a"))
    ax.set_xlim(c[0]-r-1.3, c[0]+r+1.3); ax.set_ylim(c[1]-r-1.3, c[1]+r+1.3)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(f"n=10 {title}", fontsize=11)
fig.suptitle("Cut B: finite container — the lattice loses, the boundary is the bill", fontsize=12)
fig.savefig(os.path.join(HERE, "shots", "cut_b_n10.png"), dpi=150, bbox_inches="tight")
print("cut_b_n10.png")

# R vs n chart
ns = sorted(int(k) for k in res)
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(ns, [res[str(n)]["lattice_R"] for n in ns], "o-", label="best lattice truncation", color="#dc2626")
ax.plot(ns, [res[str(n)]["opt_R"] for n in ns], "s-", label="optimizer (checker-verified)", color="#2563eb")
ax.plot(ns, [res[str(n)]["published_R"] for n in ns], "x--", label="published optimum (Packomania)", color="#16a34a")
ax.set_xlabel("n (unit circles)"); ax.set_ylabel("enclosing radius R")
ax.set_title("Cut B: enclosing radius vs n — lattice vs optimizer vs published")
ax.legend(); ax.grid(alpha=0.3)
fig.savefig(os.path.join(HERE, "shots", "cut_b_curve.png"), dpi=150, bbox_inches="tight")
print("cut_b_curve.png")

# density chart
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(ns, [n/res[str(n)]["opt_R"]**2 for n in ns], "s-", color="#2563eb", label="finite-container density n/R^2")
ax.axhline(math.pi/(2*math.sqrt(3)), color="#dc2626", ls="--", label="Eisenstein infinite-plane density")
ax.set_xlabel("n"); ax.set_ylabel("density")
ax.set_title("Finite density climbs toward the Eisenstein value from below — boundary debt amortizes")
ax.legend(); ax.grid(alpha=0.3)
fig.savefig(os.path.join(HERE, "shots", "cut_b_density.png"), dpi=150, bbox_inches="tight")
print("cut_b_density.png")
