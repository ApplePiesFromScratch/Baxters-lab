import json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

HERE = os.path.dirname(os.path.abspath(__file__))
SQ3 = math.sqrt(3)

# --- Render 1: Eisenstein lattice packing with primitive cell ---
fig, ax = plt.subplots(figsize=(7,7))
e1 = np.array([2.0,0.0]); e2 = np.array([1.0,SQ3])
centers = []
for a in range(-3,4):
    for b in range(-3,4):
        centers.append(a*e1+b*e2)
for c in centers:
    ax.add_patch(Circle(c, 1.0, fill=False, lw=1.2, color="#2563eb"))
    ax.plot(*c, "o", ms=3, color="#2563eb")
# primitive rhombus at origin
rh = np.array([[0,0], e1, e1+e2, e2, [0,0]])
ax.plot(rh[:,0], rh[:,1], color="#dc2626", lw=2)
ax.add_patch(Circle((0,0), 1.0, fill=True, alpha=0.25, color="#dc2626"))
# Delaunay triangle
tri = np.array([[0,0], e1, e2, [0,0]])
ax.plot(tri[:,0], tri[:,1], color="#16a34a", lw=1.6, ls="--")
ax.set_xlim(-5.2,5.2); ax.set_ylim(-5.2,5.2); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Eisenstein lattice: density pi/(2 sqrt(3)) = 0.9068996821\n"
             "red: primitive cell (2 sqrt(3) r^2)   green: Delaunay triangle", fontsize=10)
fig.savefig(os.path.join(HERE,"shots","hex_lattice.png"), dpi=150, bbox_inches="tight")
print("hex_lattice.png")

# --- Render 2: Apollonian gasket (circles with k <= 2000 for legibility) ---
data = json.load(open(os.path.join(HERE,"cut_c_results.json")))
fig, ax = plt.subplots(figsize=(7,7))
ax.add_patch(Circle((0,0),1.0, fill=False, lw=2, color="black"))
drawn = 0
for k,x,y in data["circles"]:
    if k > 0 and k <= 2000:
        ax.add_patch(Circle((x,y), 1.0/k, fill=False, lw=0.4, color="#7c3aed"))
        drawn += 1
ax.set_xlim(-1.05,1.05); ax.set_ylim(-1.05,1.05); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(f"Integral Apollonian gasket (-1,2,2,3): {drawn} circles drawn (k<=2000)\n"
             "density passes 0.9069 at generation 3, reaches 0.9977 by generation 12", fontsize=10)
fig.savefig(os.path.join(HERE,"shots","apollonian.png"), dpi=150, bbox_inches="tight")
print(f"apollonian.png ({drawn} circles)")

# density growth chart
gens = data["generations"]
fig, ax = plt.subplots(figsize=(7,4.2))
ax.plot([g[0] for g in gens], [g[2] for g in gens], "o-", color="#7c3aed")
ax.axhline(math.pi/(2*SQ3), color="#dc2626", ls="--", label="Eisenstein density 0.9069")
ax.axhline(1.0, color="gray", ls=":", label="full coverage 1.0")
ax.set_xlabel("generation"); ax.set_ylabel("density (exact sum of 1/k^2)")
ax.set_title("Apollonian density growth vs Eisenstein density"); ax.legend(); ax.grid(alpha=0.3)
fig.savefig(os.path.join(HERE,"shots","apollonian_density.png"), dpi=150, bbox_inches="tight")
print("apollonian_density.png")
