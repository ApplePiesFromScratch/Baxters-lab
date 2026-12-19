"""RATE v8 diagnostic: anchor + mechanism pricing + diag plot.

Cut: post-hoc diagnostic readings on the v8 evolved config as
printed in rate8_run.log (refine r2 places, 2dp). No selection,
no bar moved. Oracle substitutions (target values swapped in)
price sensitivity only -- they are not search results.
Procedures: rate_wave8.readings/flow_agree/wave_agree (same
reading procedures as the sealed run).
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import numpy as np
import rate_wave8 as rw

EVOLVED = (110.0, [(686.25, 83.67, 0.53, 0.28, 0.39),
                   (1081.09, 98.40, 0.80, 0.16, 0.23),
                   (2438.74, 133.20, 0.40, 0.15, 0.42),
                   (3193.66, 204.92, 0.39, 0.10, 0.26),
                   (488.93, 154.97, 0.40, 0.00, 0.10)])
SHAPE = (110.0, [(1086, 154, 0.72, 0.29, 0.33), (743, 186, 0.34, 0.19, 0.22),
                 (2525, 50, 1.36, 0.25, 0.65), (642, 114, 0.72, 0.14, 0.0),
                 (3135, 193, 0.82, 0.26, 0.05)])
TARGET = rw.TARGET

def score(cfg):
    rd = rw.readings(cfg)
    return rw.flow_agree(rd), rw.wave_agree(rd, "G1"), rw.wave_agree(rd, "G2")

def place_iso(cfg, k, name):
    src = rw.source_pulse(cfg[0]) if name == "G1" else rw.SRC_G2
    res = rw.propagate(cfg, src, upto=k + 1)
    v, flow = res
    bv, br = rw.T[name]["flow"][k]
    return 0.5 * rw.agree(rw.spec(flow[k][0]), bv) + 0.5 * rw.agree(rw.spec(flow[k][1]), br)

def sub(cfg, k, place):
    f0, places = cfg[0], list(cfg[1]); places[k] = place
    return (f0, places)

if __name__ == "__main__":
    f, g1, g2 = score(EVOLVED)
    print(f"anchor evolved(2dp printed): flow={f:.3f} G1={g1:.3f} G2={g2:.3f}  (log: 0.903/0.829/0.943)")
    f, g1, g2 = score(SHAPE)
    print(f"anchor shape(printed):      flow={f:.3f} G1={g1:.3f} G2={g2:.3f}  (log: 0.414/0.703/0.420)")

    print("per-place readings by isolation (evolved):")
    for k in range(5):
        a, b = place_iso(EVOLVED, k, "G1"), place_iso(EVOLVED, k, "G2")
        print(f"  place {k}: G1={a:.3f} G2={b:.3f} mean={(a+b)/2:.3f} min={min(a,b):.3f}")

    # g-gauge plant: readings must not move when g alone moves
    g_one = (110.0, [(F, B, 1.0, be, ga) for (F, B, g, be, ga) in EVOLVED[1]])
    g_big = (110.0, [(F, B, g * 3.7, be, ga) for (F, B, g, be, ga) in EVOLVED[1]])
    print("g plant g=1.0 :", tuple(round(x, 6) for x in score(g_one)))
    print("g plant g*3.7 :", tuple(round(x, 6) for x in score(g_big)))

    # oracle sensitivity substitutions (pricing only)
    p0 = EVOLVED[1][0]
    print("oracle F0 686->730 only :", tuple(round(x, 3) for x in score(sub(EVOLVED, 0, (730.0,) + p0[1:]))))
    print("oracle place0->target   :", tuple(round(x, 3) for x in score(sub(EVOLVED, 0, TARGET[1][0]))))
    p4 = EVOLVED[1][4]
    print("oracle p4 beta/gamma->tgt:", tuple(round(x, 3) for x in score(sub(EVOLVED, 4, p4[:3] + (0.18, 0.25)))))
    both = sub(sub(EVOLVED, 0, TARGET[1][0]), 4, p4[:3] + (0.18, 0.25))
    print("oracle p0 + p4bg        :", tuple(round(x, 3) for x in score(both)))
    allf = (110.0, [(TARGET[1][k][0],) + EVOLVED[1][k][1:] for k in range(5)])
    print("oracle all F->target    :", tuple(round(x, 3) for x in score(allf)))

    print("F0 sweep (place0 F only):")
    sweep = []
    for F in range(640, 781, 20):
        c = sub(EVOLVED, 0, (float(F),) + p0[1:])
        _, gg1, _ = score(c)
        sweep.append((F, gg1, place_iso(c, 0, "G1"), place_iso(c, 0, "G2")))
        print(f"  F={F}: G1wave={gg1:.3f} place0 G1={sweep[-1][2]:.3f} G2={sweep[-1][3]:.3f}")

    # --- plot ---
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    freqs = np.fft.rfftfreq(rw.N - 1000, 1 / rw.SR)
    rd_e, rd_s = rw.readings(EVOLVED), rw.readings(SHAPE)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, name in ((axes[0][0], "G1"), (axes[0][1], "G2")):
        for rd, lab in ((rw.T, "target"), (rd_e, "v8 evolved flow"), (rd_s, "v8 shape-fit")):
            s = rd[name]["wave"]; s = s / s.max()
            ax.plot(freqs, 20 * np.log10(np.maximum(s, 1e-4)), lw=0.8, label=lab)
        ax.set_xlim(0, 4000); ax.set_ylim(-60, 3)
        ax.set_title(f"{name} final spectrum (max-normalized, dB)")
        ax.set_xlabel("Hz"); ax.legend(fontsize=8)
    ax = axes[1][0]
    v7 = [0.832, 0.843, 0.843, 0.818, 0.835]
    v8 = [0.894, 0.900, 0.914, 0.914, 0.892]
    x = np.arange(5)
    ax.bar(x - 0.2, v7, 0.4, label="v7 place_flow")
    ax.bar(x + 0.2, v8, 0.4, label="v8 refine r2 place_flow")
    ax.axhline(0.9, ls="--", lw=0.8, color="grey")
    ax.set_xticks(x); ax.set_xlabel("place"); ax.set_ylim(0.7, 1.0)
    ax.set_title("per-place flow readings (log values)"); ax.legend(fontsize=8)
    ax = axes[1][1]
    Fs = [s[0] for s in sweep]
    ax.plot(Fs, [s[1] for s in sweep], "o-", label="G1 final wave")
    ax.plot(Fs, [s[2] for s in sweep], "s-", label="place0 G1 reading")
    ax.plot(Fs, [s[3] for s in sweep], "^-", label="place0 G2 reading")
    ax.axvline(730, ls="--", lw=0.8, color="grey"); ax.axvline(686.25, ls=":", lw=0.8, color="red")
    ax.axhline(0.9, ls="--", lw=0.8, color="grey")
    ax.set_xlabel("place0 F (Hz)"); ax.set_title("F0 sensitivity (oracle sweep)")
    ax.legend(fontsize=8)
    fig.suptitle("RATE waveforms v8 diagnostic — B1 FAIL (G1 0.829, G2 0.943), B2 FAIL (shape G1 0.703), B3 PASS")
    fig.tight_layout()
    out = HERE / "shots" / "rate_wave_diag.png"
    fig.savefig(out, dpi=130)
    print(f"diag written: {out}")
