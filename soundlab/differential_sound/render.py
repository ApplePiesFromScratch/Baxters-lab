import json, os, sys, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsound import Medium1D, Medium2D, packet_signal, C0

HERE = os.path.dirname(os.path.abspath(__file__))
SH = os.path.join(HERE, "shots")
os.makedirs(SH, exist_ok=True)
R = json.load(open(os.path.join(HERE, "results.json")))

# dispersion chart
LAMS = [80, 60, 40, 30, 20]
freq = [1 / l for l in LAMS]
sp = R["S1 ordering"]["detail"]["speeds"]
sp0 = R["S1 plant load-free"]["detail"]["speeds"]
spv = R["S1 plant rate-weight"]["detail"]["speeds"]
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.plot(freq, sp, "o-", label="loaded medium (rate-weighted loading)")
ax.plot(freq, sp0, "s--", label="load-free plant (h=0 cut)")
ax.plot(freq, [abs(s) for s in spv], "^:", label="|v|-weighted plant (ordering destroyed)")
ax.set_xlabel("carrier frequency (cycles per cell)"); ax.set_ylabel("phase speed (cells/latch)")
ax.set_title("S1 dispersion as loaded history"); ax.legend(fontsize=8); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(f"{SH}/dispersion.png", dpi=150); plt.close(fig)

# boundary chart
MS = [0, 0.25, 0.5, 1, 2]
ex = R["S2 interface excess monotone"]["detail"]["excess"]
dr = R["S2 interface excess monotone"]["detail"]["drag_total"]
refl = R["S2 reflection reading (labelled comparison)"]["measured_amp_ratio"]
clas = R["S2 reflection reading (labelled comparison)"]["classical_(G2-G1)/(G2+G1)"]
fig, ax1 = plt.subplots(figsize=(7, 4.2))
ax1.plot(MS, ex, "o-", color="tab:red", label="interface load excess")
ax1.plot(MS, dr, "s-", color="tab:orange", label="drag load total")
ax1.set_xlabel("support mismatch m"); ax1.set_ylabel("load (h units)"); ax1.grid(alpha=.3)
ax2 = ax1.twinx()
ax2.plot(MS, refl, "^--", color="tab:blue", label="measured reflected amp ratio")
ax2.plot(MS, clas, "v:", color="tab:cyan", label="classical (G2-G1)/(G2+G1) [comparison reading]")
ax2.set_ylabel("reflected amplitude ratio")
ax1.set_title("S2 drag at boundaries: mismatch manufactures load")
h1, l1 = ax1.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, fontsize=7)
fig.tight_layout(); fig.savefig(f"{SH}/boundary.png", dpi=150); plt.close(fig)

# threshold chart
GRID = [0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10]
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.plot(GRID, R["S3 threshold exists"]["detail"]["thd_vent"], "o-", label="venting on (A*=8 sustained)")
ax.plot(GRID, R["S3 novent plant"]["detail"]["thd_novent"], "s-", label="venting disabled (A*=1)")
ax.plot(GRID, R["S3 loadfree plant"]["detail"]["thd_free"], "^--", label="load-free (linear cut)")
ax.axhline(0.10, color="gray", ls=":")
ax.set_xlabel("drive amplitude A"); ax.set_ylabel("harmonic distortion (energy fraction)")
ax.set_title("S3 venting threshold in sound"); ax.legend(fontsize=8); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(f"{SH}/threshold.png", dpi=150); plt.close(fig)

# whirlpool curves
m = Medium2D(61, vent=3.0, lam=0.02, leak=0.002); c = 30
yy, xx = np.mgrid[0:61, 0:61]; rad = np.sqrt((xx-c)**2 + (yy-c)**2)
ring = (rad >= 6) & (rad < 9)
omega = 2 * np.pi / 30 * 0.447
cs, rs, ts = [], [], []
for i in range(8000):
    m.step(drive_val=4.5 * np.sin(omega * i))
    if i % 25 == 0:
        cs.append(float(m.h[c, c])); rs.append(float(m.h[ring].mean())); ts.append(i)
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.plot(ts, cs, label="centre site load h"); ax.plot(ts, rs, label="ring mean load h")
ax.axhline(6.0, color="gray", ls=":", label="capacity")
ax.set_xlabel("latch"); ax.set_ylabel("loaded history h")
ax.set_title("S4 whirlpool: centre pulses simplicity, remains load maximum")
ax.legend(fontsize=8); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(f"{SH}/whirlpool.png", dpi=150); plt.close(fig)
fig, ax = plt.subplots(figsize=(5.5, 5))
im = ax.imshow(m.h, cmap="inferno"); ax.set_title("S4 final load field h")
fig.colorbar(im); fig.tight_layout(); fig.savefig(f"{SH}/load_field.png", dpi=150); plt.close(fig)

# ---- audible artifacts ----
# Superseded 2026-12-17: the original write_wav mapped latch time to
# 7-13 Hz carriers (infrasonic) and windowed packets from drive time.
# render_audio.py carries the diagnosis and the fixed mapping.
import render_audio
render_audio.render_s1()
render_audio.render_s3()
print("renders + wavs done")
