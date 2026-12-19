"""Renders for the Differential Propagation instrument.
Reads results.json (from check_dp.py) plus fresh field snapshots."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import dp

HERE = Path(__file__).parent
SHOTS = HERE / "shots"
SHOTS.mkdir(exist_ok=True)
R = json.loads((HERE / "results.json").read_text())


def front_speed():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    hs = [0, 2, 5, 10]
    for h in hs:
        hist = R["B1"]["hist"][str(h)]
        ax1.plot(range(1, len(hist) + 1), hist, label=f"h0={h}")
    ax1.set_xlabel("latch"); ax1.set_ylabel("front radius (cells)")
    ax1.set_title("B1: loaded history slows the front")
    ax1.legend(); ax1.grid(alpha=0.3)
    speeds = [R["B1"]["radii"][i] / 60 for i in range(4)]
    ax2.plot(hs, speeds, "o-")
    for h, s in zip(hs, speeds):
        ax2.annotate(f"{s:.3f}", (h, s), textcoords="offset points", xytext=(4, 4))
    ax2.set_xlabel("seed loaded history h0"); ax2.set_ylabel("front speed (cells/latch)")
    ax2.set_title("Speed strictly decreasing in load")
    ax2.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(SHOTS / "front_speed.png", dpi=130); plt.close(fig)


def threshold():
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    flat = R["B3"]["flat"]
    vents = sorted(flat, key=float)
    hmax = [flat[v]["h_max"] for v in vents]
    casc = [flat[v]["cascades"] for v in vents]
    x = [float(v) for v in vents]
    ax.semilogy(x, hmax, "o-", label="peak load h_max (flat field)")
    ax.axhline(16, color="r", ls="--", label="2*cap boundary")
    ax.axvline(0.7, color="g", ls=":", label="v* = 0.7")
    for xi, ci in zip(x, casc):
        if ci:
            ax.annotate("cascade", (xi, 20), rotation=90, fontsize=7, color="r")
    ax.set_xlabel("vent rate (load units per latch)")
    ax.set_ylabel("peak site load (log scale)")
    ax.set_title("B3: venting threshold — below v* the field runs away, above it stays bounded")
    ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(SHOTS / "threshold.png", dpi=130); plt.close(fig)


def whirlpool():
    # radial profiles + center/ring time series + field snapshots
    prof = R["B4"]["profiles"]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    for t, p in prof.items():
        rs = sorted(p, key=int)
        axes[0].plot([int(r) for r in rs], [p[r] for r in rs], label=f"t={int(t)+1}")
    axes[0].set_yscale("log")
    axes[0].set_xlabel("Manhattan radius"); axes[0].set_ylabel("mean load h (log)")
    axes[0].set_title("Whirlpool radial profiles (vent=2, sealed)")
    axes[0].legend(fontsize=8); axes[0].grid(alpha=0.3)
    ch = R["B4"]["center_hist"]; rh = R["B4"]["ring_hist"]
    axes[1].plot(ch, label="center 3x3")
    axes[1].plot(rh, label="ring r=6-8")
    axes[1].set_yscale("log")
    axes[1].set_xlabel("latch"); axes[1].set_ylabel("mean load (log)")
    axes[1].set_title("Center runs away at vent=2 (drag feedback)")
    axes[1].legend(); axes[1].grid(alpha=0.3)
    probe = R["B4_probe"]
    vs = sorted(probe, key=int)
    axes[2].plot([int(v) for v in vs], [probe[v]["center"] for v in vs], "o-", label="center")
    axes[2].plot([int(v) for v in vs], [probe[v]["ring"] for v in vs], "s-", label="ring")
    axes[2].plot([int(v) for v in vs], [probe[v]["flux"] for v in vs], "^-", label="outward flux")
    axes[2].set_xlabel("vent rate"); axes[2].set_ylabel("load / flux")
    axes[2].set_title("Probe: vent >= 3 bounds the center")
    axes[2].legend(); axes[2].grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(SHOTS / "whirlpool.png", dpi=130); plt.close(fig)

    # field snapshots at vent=6 (bounded whirlpool regime)
    f = dp.Field(n=41, exact=False)
    for y in range(41):
        for x in range(41):
            f.h[y][x] = 2.0
    c = 20
    mask = [[abs(x - c) <= 1 and abs(y - c) <= 1 for x in range(41)] for y in range(41)]
    snaps = {}
    for t in range(200):
        f.step(6.0, 1.0, drive_mask=mask)
        if t in (9, 49, 99, 199):
            snaps[t] = np.array([[float(f.h[y][x]) for x in range(41)] for y in range(41)])
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.6))
    for ax, (t, img) in zip(axes, snaps.items()):
        im = ax.imshow(np.log1p(img), cmap="inferno", vmin=0, vmax=np.log1p(12))
        ax.set_title(f"latch {t+1}"); ax.axis("off")
    fig.suptitle("Whirlpool field, vent=6: driven center vents, load ring propagates outward (log load)")
    fig.colorbar(im, ax=axes, shrink=0.8)
    fig.savefig(SHOTS / "whirlpool_frames.png", dpi=130); plt.close(fig)


def cascade_frames():
    # below-threshold runaway vs above-threshold bounded
    fig, axes = plt.subplots(2, 3, figsize=(12, 7))
    for row, vr in enumerate((0.4, 0.8)):
        f = dp.Field(n=41, exact=False)
        for y in range(41):
            for x in range(41):
                f.h[y][x] = 5.5 + ((31 * x + 17 * y) % 7) / 10
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                f.h[20 + dy][20 + dx] = 7.5
        snaps = {}
        for t in range(120):
            f.step(vr, 0.2)
            if t in (19, 59, 119):
                snaps[t] = np.array([[float(f.h[y][x]) for x in range(41)] for y in range(41)])
        for ax, (t, img) in zip(axes[row], snaps.items()):
            im = ax.imshow(np.log1p(img), cmap="inferno", vmin=0, vmax=np.log1p(60))
            ax.set_title(f"vent={vr} latch {t+1}"); ax.axis("off")
    fig.suptitle("Cascade collapse below v* (top, vent=0.4) vs bounded venting above v* (bottom, vent=0.8)")
    fig.colorbar(im, ax=axes, shrink=0.7)
    fig.savefig(SHOTS / "cascade_frames.png", dpi=130); plt.close(fig)


if __name__ == "__main__":
    front_speed(); threshold(); whirlpool(); cascade_frames()
    print("renders done:", sorted(p.name for p in SHOTS.glob("*.png")))
