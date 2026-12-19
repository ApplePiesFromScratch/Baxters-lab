"""Sealed bars B1-B5 for Baxter Voice Engine. Run: python3 check_voice_engine.py
Writes results.json, renders wavs + shots. Bars from SEAL.md (commit 4adf9b8)."""
import numpy as np, json, sys
from pathlib import Path
from scipy.signal import find_peaks, welch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parent))
from engine import (N, FS_I, FS_OUT, area_profile, measure_formants,
                    transfer_function, render, write_wav, Tract, GlottalSource)

HERE = Path(__file__).parent
SHOTS = HERE / "shots"; SHOTS.mkdir(exist_ok=True)
TARGETS = {"a": (730, 1090), "i": (270, 2290), "u": (300, 870)}
VOW = json.load(open(HERE / "vowels.json"))
results = {}
ok_all = True

def bar(name, cond, detail):
    global ok_all
    ok_all = ok_all and bool(cond)
    results[name] = {"pass": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + " | " + detail)

def areas(v):
    return area_profile(VOW[v]["params"])

# ---------- B1: geometry reaches formants + stretch plant ----------
b1 = {}
for v, (t1, t2) in TARGETS.items():
    F1, F2, F3, *_ = measure_formants(areas(v))
    b1[v] = (F1, F2, F3)
    e1, e2 = abs(F1 - t1) / t1, abs(F2 - t2) / t2
    bar(f"B1-{v}", e1 <= 0.10 and e2 <= 0.10,
        f"F1={F1:.0f} (tgt {t1}, {e1*100:.1f}%) F2={F2:.0f} (tgt {t2}, {e2*100:.1f}%) F3={F3}")
# stretch plant: same profile on N=53
p = VOW["a"]["params"]
A53 = area_profile([p[0], p[1], p[2] * 53 / 44, p[3] * 53 / 44, p[4], p[5], p[6], p[7] * 53 / 44], n=53)
# transfer_function uses FS_I for 44; for 53 sites latch rate scales: emulate by freq scale
F1s, F2s, *_ = measure_formants(A53)
ratio = F1s / b1["a"][0]
# cheat: resonator bank at targets does not move (by construction, voice.py)
bar("B1-plant-stretch", 0.70 <= ratio <= 0.92,
    f"stretched F1={F1s:.0f} ratio={ratio:.3f} (expect ~0.83); resonator cheat ratio=1.000 by construction")

# ---------- B5a: uniform tube odd harmonics ----------
Fu1, Fu2, Fu3, *_ = measure_formants(np.full(N, 3.0))
bar("B5a-uniform", abs(Fu1 - 500) / 500 <= 0.10 and 2.7 <= Fu2 / Fu1 <= 3.3 and 4.5 <= Fu3 / Fu1 <= 5.5,
    f"F1={Fu1:.0f} F2/F1={Fu2/Fu1:.2f} F3/F1={Fu3/Fu1:.2f} (c/4L=500)")

# ---------- renders: vowels + phrase ----------
def steady(audio, a=0.15, b=0.45):
    return audio[int(a * FS_OUT):int(b * FS_OUT)]

audios = {}
for v in "aiu":
    aud, _, _ = render(areas(v), 0.7, f0=120)
    audios[v] = aud
    write_wav(HERE / f"vowel_{v}.wav", aud)
print("vowels rendered")

# phrase: /a/ -> /i/ -> /u/ -> /a/ geometry morph with F0 contour
def lerp_params(p, q, t):
    return [a + (b - a) * t for a, b in zip(p, q)]
SEQ = [("a", 0.0), ("a", 0.45), ("i", 0.95), ("i", 1.35), ("u", 1.85), ("u", 2.2), ("a", 2.7)]
def phrase_areas(t):
    for (v0, t0), (v1, t1) in zip(SEQ, SEQ[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-9)
            u = u * u * (3 - 2 * u)
            return area_profile(lerp_params(VOW[v0]["params"], VOW[v1]["params"], u))
    return areas("a")
def phrase_f0(t):
    return 125 - 18 * (t / 2.7) + 12 * np.exp(-((t - 1.1) ** 2) / 0.08)
phrase, _, _ = render(phrase_areas, 2.7, f0_fn=phrase_f0)
write_wav(HERE / "phrase_aiua.wav", phrase)
print("phrase rendered")

# ---------- B2: loaded history priced ----------
A_a = areas("a")
# noise-probe transfer estimates early vs late, loaded and load-free
def probe_windows(load_free):
    aud, tr, _ = render(A_a, 2.0, source="noise", amp=0.8, load_free=load_free)
    return aud, tr
def bw_centre(audio, t0, t1):
    seg = audio[int(t0 * FS_OUT):int(t1 * FS_OUT)]
    f, Pxx = welch(seg, FS_OUT, nperseg=4096)
    mag = 10 * np.log10(Pxx + 1e-15)
    # smooth
    k = np.ones(9) / 9
    mags = np.convolve(mag, k, mode="same")
    band = (f >= 700) & (f <= 1600)
    fb, mb = f[band], mags[band]
    pk = int(np.argmax(mb))
    fc = fb[pk]
    half = mb[pk] - 3.0
    lo = pk
    while lo > 0 and mb[lo] > half: lo -= 1
    hi = pk
    while hi < len(mb) - 1 and mb[hi] > half: hi += 1
    bw = float(fb[hi] - fb[lo])
    return float(fc), max(bw, float(fb[1] - fb[0])), f, mags

aud_lf, _ = probe_windows(True)
aud_ld, tr_ld = probe_windows(False)
fc_lf, bw_lf, f_ax, mag_lf = bw_centre(aud_lf, 1.5, 1.9)
fc_e, bw_e, _, mag_e = bw_centre(aud_ld, 0.05, 0.45)
fc_l, bw_l, _, mag_l = bw_centre(aud_ld, 1.5, 1.9)
bar("B2a-bandwidth", bw_l >= 1.25 * bw_lf,
    f"F2 BW loaded-late={bw_l:.0f}Hz loadfree={bw_lf:.0f}Hz ratio={bw_l/bw_lf:.2f} (bar 1.25)")
bar("B2b-dispersion-drop", fc_l <= 0.995 * fc_e,
    f"F2 centre early={fc_e:.0f} late={fc_l:.0f} drop={(1-fc_l/fc_e)*100:.2f}% (bar >=0.5%)")
# voiced F0 sag
aud_v_ld, _, src_ld = render(A_a, 2.0, f0=120)
aud_v_lf, _, src_lf = render(A_a, 2.0, f0=120, load_free=True)
def sag_ratio(src):
    f0s = np.array(src.f0_track)
    return float(f0s[-30:].mean() / f0s[:12].mean())
r_ld, r_lf = sag_ratio(src_ld), sag_ratio(src_lf)
bar("B2c-f0-sag", r_ld <= 0.97 and 0.99 <= r_lf <= 1.01,
    f"F0 late/early loaded={r_ld:.3f} (bar <=0.97) loadfree={r_lf:.3f} (bar 0.99-1.01)")
write_wav(HERE / "a_loaded.wav", aud_v_ld)
write_wav(HERE / "a_loadfree.wav", aud_v_lf)
# plant: h=0 exact recovery
aud_p1, _, _ = render(A_a, 0.6, tract_kw=dict(lam=0.0, kd=0.0), load_free=False)
# source load still on in p1; compare tract-only via noise source instead
aud_p1, _, _ = render(A_a, 0.6, source="noise", amp=0.8, tract_kw=dict(lam=0.0, kd=0.0))
aud_p2, _, _ = render(A_a, 0.6, source="noise", amp=0.8, load_free=True)
md = float(np.max(np.abs(aud_p1 - aud_p2)))
bar("B2-plant-h0", md == 0.0, f"max abs diff h=0 vs load-free = {md}")

# ---------- B3: venting threshold ----------
def measure_f0(seg, fs=FS_OUT):
    x = seg - seg.mean()
    ac = np.correlate(x, x, mode="full")[len(x) - 1:]
    lo, hi = int(fs / 300), int(fs / 60)
    lag = lo + int(np.argmax(ac[lo:hi]))
    return fs / lag

def distortion(audio):
    """Sideband distortion (seal restatement 3): energy at harmonic
    offsets 0.15-0.45 F0 (modulation sidebands from reconfiguration
    pulses) over total band energy."""
    seg0 = audio[int(0.7 * FS_OUT):int(1.2 * FS_OUT)]
    f0 = measure_f0(seg0)
    seg = seg0 * np.hanning(len(seg0))
    S = np.abs(np.fft.rfft(seg, 1 << 16))
    fr = np.fft.rfftfreq(1 << 16, 1 / FS_OUT)
    band = (fr >= 300) & (fr <= 4000)
    tot = float((S[band] ** 2).sum())
    side = 0.0
    k = 1
    while k * f0 <= 4000:
        m = band & (np.abs(fr - k * f0) >= 0.15 * f0) & (np.abs(fr - k * f0) <= 0.45 * f0)
        side += float((S[m] ** 2).sum())
        k += 1
    return side / tot

amps = [0.25, 0.5, 1, 2, 4, 8, 16]
sweep = {}
for vent in (True, False):
    Ds = []
    for A_ in amps:
        aud, _, _ = render(A_a, 1.2, amp=A_, vent=vent)
        Ds.append(distortion(aud))
        if vent and A_ == 1:
            write_wav(HERE / "cascade_clean.wav", aud)
        if not vent and A_ == 8:
            write_wav(HERE / "cascade_driven.wav", aud)
    sweep[vent] = Ds
    print("vent" if vent else "novent", [round(d, 3) for d in Ds])
def thresh(Ds):
    for A_, D in zip(amps, Ds):
        if D > 0.15: return A_
    return None
A_v, A_nv = thresh(sweep[True]), thresh(sweep[False])
Ds_lf = []
for A_ in amps:
    aud, _, _ = render(A_a, 1.2, amp=A_, load_free=True)
    Ds_lf.append(distortion(aud))
bar("B3-threshold", A_v is not None and A_nv is not None and A_v >= 2 * A_nv and sweep[True][2] < 0.15,
    f"A*_vent={A_v} A*_novent={A_nv} ratio={(A_v/A_nv) if (A_v and A_nv) else None} D_vent(1)={sweep[True][2]:.3f}")
bar("B3-plant-loadfree", max(Ds_lf) < 0.15, f"load-free max D={max(Ds_lf):.3f} over amps")

# ---------- B5b: sealed lips ----------
aud_open, tr_open, _ = render(A_a, 1.0, rad=1.0)
aud_seal, tr_seal, _ = render(A_a, 1.0, rad=0.0)
r_open = float(np.sqrt(np.mean(aud_open ** 2))); r_seal = float(np.sqrt(np.mean(aud_seal ** 2)))
bar("B5b-sealed-lips", r_seal < 0.01 * r_open and tr_seal.h.mean() >= 3 * tr_open.h.mean(),
    f"rms sealed/open={r_seal/max(r_open,1e-12):.4f} (bar <0.01); mean h sealed={tr_seal.h.mean():.2f} open={tr_open.h.mean():.2f} ratio={tr_seal.h.mean()/max(tr_open.h.mean(),1e-9):.2f} (bar >=3)")

# ---------- B4: James articulation drive ----------
mm = np.genfromtxt(HERE.parent / "mouth_map" / "mouth.csv", delimiter=",", names=True)
ac = np.genfromtxt(HERE.parent / "mouth_map" / "acoustics.csv", delimiter=",", names=True)
T_END = 20.0
tgrid = np.arange(0, T_END, 0.01)
ap = np.interp(tgrid, mm["t_s"], mm["aperture_norm"])
ap = np.convolve(ap, np.ones(5) / 5, mode="same")
ap_n = ap / np.percentile(ap, 95)
mot = np.abs(np.gradient(ap_n))
mot_n = mot / np.percentile(mot, 95)
f0t = np.interp(tgrid, ac["t_s"], ac["f0_hz"])
rms_orig = np.interp(tgrid, ac["t_s"], ac["rms"])
base = VOW["a"]["params"]
def drive_areas(opening):
    def fn(t):
        o = float(np.interp(t, tgrid, opening))
        p = list(base)
        p[6] = 0.15 + 5.0 * min(o, 1.2)          # lip area from opening level
        p[5] = base[5] * (0.55 + 0.6 * min(o, 1.2))  # jaw/oral scaling
        return area_profile(p)
    return fn
def f0_drive(t):
    f = float(np.interp(t, tgrid, f0t))
    return f if f > 60 else 120.0
# voicing gate via amp envelope: use f0_fn + custom render loop for gating
def render_driven(opening, seed=5):
    nsteps = int(T_END * FS_I)
    tr = Tract(area_profile(base), seed=seed)
    src = GlottalSource(f0=120, amp=1.0, load=True)
    out = np.zeros(nsteps)
    block = int(FS_I * 0.01)
    fn = drive_areas(opening)
    for k in range(nsteps):
        if k % block == 0:
            tr.set_areas(fn(k / FS_I))
            src.set_f0(f0_drive(k / FS_I))
            src.amp = 1.0 if float(np.interp(k / FS_I, tgrid, f0t)) > 60 else 0.0
        out[k] = tr.step(src.step())
    from scipy.signal import resample_poly
    return resample_poly(out, 441, 880)
def env_r(audio):
    win = int(FS_OUT * 0.01)
    n = len(audio) // win
    env = np.sqrt(np.mean(audio[:n * win].reshape(n, win) ** 2, axis=1))
    env = np.interp(tgrid, np.arange(n) * 0.01, env)
    best = (-2, 0)
    for lag in range(-30, 31):
        e = np.roll(env, lag)
        r = np.corrcoef(e[40:-40], rms_orig[40:-40])[0, 1]
        if r > best[0]: best = (float(r), lag * 10)
    return best, env
aud_lv = render_driven(ap_n)
aud_mo = render_driven(mot_n)
rng = np.random.default_rng(3)
blocks = ap_n.reshape(-1, 50).copy()
rng.shuffle(blocks, axis=0)
aud_sh = render_driven(blocks.ravel())
r_lv, env_lv = env_r(aud_lv)
r_mo, env_mo = env_r(aud_mo)
r_sh, _ = env_r(aud_sh)
bar("B4-level-vs-motion", r_lv[0] >= r_mo[0] + 0.10 and r_lv[0] >= r_sh[0] + 0.10,
    f"r_level={r_lv[0]:.3f}@{r_lv[1]}ms r_motion={r_mo[0]:.3f}@{r_mo[1]}ms r_shuffled={r_sh[0]:.3f} (bars +0.10)")
write_wav(HERE / "james_driven.wav", aud_lv)
write_wav(HERE / "james_motion.wav", aud_mo)

# ---------- renders: spectrograms + charts ----------
fig, axes = plt.subplots(4, 1, figsize=(9, 9), sharex=False)
for ax, (name, aud) in zip(axes, [("/a/", audios["a"]), ("/i/", audios["i"]), ("/u/", audios["u"]), ("phrase a-i-u-a", phrase)]):
    ax.specgram(aud, Fs=FS_OUT, NFFT=1024, noverlap=768, cmap="magma", vmin=-90, vmax=-20)
    ax.set_ylim(0, 4000); ax.set_title(name); ax.set_ylabel("Hz")
axes[-1].set_xlabel("s")
fig.tight_layout(); fig.savefig(SHOTS / "spectrograms.png", dpi=130); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(f_ax, mag_lf, label="load-free late", lw=1)
ax.plot(f_ax, mag_e, label="loaded early", lw=1)
ax.plot(f_ax, mag_l, label="loaded late", lw=1)
ax.set_xlim(100, 3500); ax.set_xlabel("Hz"); ax.set_ylabel("dB (noise-probe PSD)")
ax.set_title("B2: loaded history widens F2 and drops its centre")
ax.legend(); fig.tight_layout(); fig.savefig(SHOTS / "load_compare.png", dpi=130); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4.2))
ax.semilogx(amps, sweep[True], "o-", label="venting on")
ax.semilogx(amps, sweep[False], "s-", label="venting off")
ax.semilogx(amps, Ds_lf, "^--", label="load-free plant")
ax.axhline(0.25, color="r", ls=":"); ax.set_xlabel("glottal drive (relative)")
ax.set_ylabel("distortion D (non-harmonic ratio)"); ax.legend()
ax.set_title("B3: venting holds the cascade threshold higher")
fig.tight_layout(); fig.savefig(SHOTS / "threshold.png", dpi=130); plt.close(fig)

fig, axes = plt.subplots(3, 1, figsize=(9, 6), sharex=True)
axes[0].plot(tgrid, rms_orig, lw=0.7); axes[0].set_ylabel("James RMS")
axes[1].plot(tgrid, env_lv, lw=0.7); axes[1].set_ylabel("level-drive env")
axes[2].plot(tgrid, env_mo, lw=0.7); axes[2].set_ylabel("motion-drive env")
axes[2].set_xlabel("s"); fig.tight_layout(); fig.savefig(SHOTS / "james_drive.png", dpi=130); plt.close(fig)

results["vowels"] = {v: {"params": VOW[v]["params"], "F": b1[v]} for v in "aiu"}
results["sweep"] = {"amps": amps, "vent": sweep[True], "novent": sweep[False], "loadfree": Ds_lf}
json.dump(results, open(HERE / "results.json", "w"), indent=1, default=str)
print("ALL PASS" if ok_all else "SOME BARS FAIL — see above")
