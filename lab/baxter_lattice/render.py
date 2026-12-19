"""Static renders: lattice portrait, RATE bench frontier chart, layer diagram."""
import json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa

SQ3 = math.sqrt(3.0)
M = np.array([[1.0, 0.0, 0.0], [0.5, SQ3/2, 0.0], [0.5, 0.0, 1.0]])

def sites(R=2):
    pts, layers = [], []
    for n in range(-R, R+1):
        for j in range(-R, R+1):
            for i in range(-R, R+1):
                pts.append(np.array([i, j, n], dtype=float) @ M)
                layers.append(n)
    return np.array(pts), np.array(layers)

pts, layers = sites(2)
# bonds d2<=2
D = pts[None, :, :] - pts[:, None, :]
d2 = np.einsum('ijk,ijk->ij', D, D)
np.fill_diagonal(d2, np.inf)

fig = plt.figure(figsize=(9, 7))
ax = fig.add_subplot(111, projection='3d')
cmap = plt.get_cmap('viridis')
cols = [cmap((n + 2) / 4) for n in layers]
for i in range(len(pts)):
    for j in range(i+1, len(pts)):
        if d2[i, j] <= 2.0 + 1e-9:
            ax.plot([pts[i,0], pts[j,0]], [pts[i,1], pts[j,1]],
                    [pts[i,2], pts[j,2]], color='0.75', lw=0.5, zorder=1)
ax.scatter(pts[:,0], pts[:,1], pts[:,2], s=90, c=cols, edgecolors='k',
           linewidths=0.4, depthshade=True, zorder=2)
ax.set_title("Baxter lattice — Eisenstein layers, offset heading (1:0), ABC, h=1\n"
             "spheres at carriers, bonds = propagation channels (d²≤2)")
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel("z (layers)")
ax.view_init(elev=18, azim=-52)
fig.tight_layout()
fig.savefig("shots/lattice_portrait.png", dpi=160)
plt.close(fig)

# layer diagram (top view, two layers)
fig, ax = plt.subplots(figsize=(7.5, 6.5))
for n, style, lab in ((0, 'o', 'layer n (A)'), (1, 's', 'layer n+1 (B, offset (1:0))')):
    P = np.array([np.array([i, j, n], dtype=float) @ M
                  for j in range(-2, 3) for i in range(-2, 3)])
    ax.scatter(P[:,0], P[:,1], marker=style, s=70, label=lab,
               edgecolors='k', linewidths=0.5)
# touching bonds in layer 0
P0 = np.array([np.array([i, j, 0], dtype=float) @ M
               for j in range(-2, 3) for i in range(-2, 3)])
for i in range(len(P0)):
    for j in range(i+1, len(P0)):
        dd = float(((P0[i]-P0[j])**2).sum())
        if abs(dd - 1.0) < 1e-9:
            ax.plot([P0[i,0], P0[j,0]], [P0[i,1], P0[j,1]], color='0.8', lw=0.7, zorder=0)
ax.set_aspect('equal')
ax.set_title("Top view: Eisenstein layers offset by heading (1:0)\n"
             "B sites sit over A–A edge midpoints; 6 touching neighbours in-plane")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("shots/layers_top.png", dpi=160)
plt.close(fig)

# RATE bench chart from select_results.json
d = json.load(open("select_results.json"))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
ax = axes[0]
grid = d["grid"]
xs = [p["density"] for p in grid]
ys = [p["composite"][1] for p in grid]
ax.scatter(xs, ys, s=14, alpha=0.5, label="Baxter family grid")
for name, b in d["classical"].items():
    dens = {"SC": math.pi/6, "BCC": math.pi*SQ3/8, "FCC": math.pi/(3*math.sqrt(2)),
            "HCP": math.pi/(3*math.sqrt(2))}[name]
    ax.scatter([dens], [b["composite"][1]], s=90, marker='X', label=name)
ch = d["chosen"]
ax.scatter([ch["density"]], [ch["composite"][1]], s=160, facecolors='none',
           edgecolors='red', linewidths=1.6, label="chosen Baxter lattice")
ax.set_xlabel("density (geometric reading)")
ax.set_ylabel("slab-seed vent events (RATE load)")
ax.set_title("RATE bench: vents vs density reading")
ax.legend(fontsize=7)
ax = axes[1]
names = ["SC", "BCC", "FCC", "HCP", "Baxter"]
slab_settle = [d["classical"][n]["composite"][3] for n in names[:4]] + [ch["composite"][3]]
spike_settle = [d["classical"][n]["composite"][4] for n in names[:4]] + [ch["composite"][4]]
x = np.arange(len(names)); w = 0.38
ax.bar(x - w/2, slab_settle, w, label="slab settle latches")
ax.bar(x + w/2, spike_settle, w, label="spike settle latches")
ax.set_xticks(x); ax.set_xticklabels(names)
ax.set_ylabel("latches to fixed point")
ax.set_title("Settling speed at equal carrier count (N=512)")
ax.legend(fontsize=7)
fig.tight_layout()
fig.savefig("shots/rate_bench_chart.png", dpi=160)
plt.close(fig)
print("renders done")
