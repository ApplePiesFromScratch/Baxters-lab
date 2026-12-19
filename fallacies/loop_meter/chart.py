"""Loop Meter chart: trajectories + resistor loads. Run from anywhere."""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from loop_meter import run

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parent / "loop_chart.png"
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))

series = [
    ("full loop (h=0.1)", run(), "#b03030"),
    ("context kept (R4 off)", run(c=F(1)), "#3060b0"),
    ("punish off (R7)", run(p=F(0)), "#30a060"),
    ("proof corrected (R8)", run(proof_correct=True), "#a06030"),
    ("poster break (name+context+proof)", run(f=F(0), c=F(1), proof_correct=True), "#202020"),
    ("hostile h=0.9 under break", run(h=F(9, 10), f=F(0), c=F(1), proof_correct=True), "#7030a0"),
]
for name, res, col in series:
    ax1.plot(range(len(res["hist"])), [float(x) for x in res["hist"]],
             label=name, color=col, linewidth=2)
ax1.axhline(0.6, color="grey", linestyle="--", linewidth=1)
ax1.text(0.2, 0.615, "ignition 3/5", fontsize=8, color="grey")
ax1.axhline(0.1, color="grey", linestyle=":", linewidth=1)
ax1.text(0.2, 0.115, "true hostility h=0.1", fontsize=8, color="grey")
ax1.set_xlabel("cycle (latch)")
ax1.set_ylabel("belief in frozen label b")
ax1.set_title("Loop Meter: belief trajectories (exact grid run)")
ax1.set_ylim(0, 1.02)
ax1.legend(fontsize=8, loc="center right")
ax1.grid(alpha=0.25)

fb = run()["reading"]
loads = [
    ("R1 filter\n(b0=0.6 cut)", run(b0=F(3, 5))["reading"] - run(b0=F(3, 5), f=F(0))["reading"]),
    ("R2 gap-fill", fb - run(g=F(0))["reading"]),
    ("R4 context\n(drop)", fb - run(c=F(1))["reading"]),
    ("R7 punish", fb - run(p=F(0))["reading"]),
    ("R8 proof\n(attribution)", fb - run(proof_correct=True)["reading"]),
]
names = [n for n, _ in loads]
vals = [float(v) for _, v in loads]
ax2.bar(names, vals, color=["#8888bb", "#b03030", "#3060b0", "#30a060", "#a06030"])
for i, v in enumerate(vals):
    ax2.text(i, v + 0.015, f"{v:.3f}", ha="center", fontsize=9)
ax2.set_ylabel("load on final belief (full − ablated)")
ax2.set_title("Resistor loads: what each step carries")
ax2.set_ylim(0, max(vals) * 1.2)
ax2.grid(axis="y", alpha=0.25)
ax2.tick_params(labelsize=8)

fig.tight_layout()
fig.savefig(out, dpi=140)
print(out)
