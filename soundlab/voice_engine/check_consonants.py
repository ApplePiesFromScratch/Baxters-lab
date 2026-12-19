"""Sealed bars C1-C6 (SEAL2.md + restatements). Run: python3 check_consonants.py
Writes results2.json, renders wavs + shots."""
import numpy as np, json, sys
from pathlib import Path
from scipy.signal import welch, find_peaks, butter, sosfilt, resample_poly
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parent))
from engine import area_profile, FS_OUT, write_wav
from consonants import render_seq, constrict, closure_area, lip_round, front_channel

HERE = Path(__file__).parent
SHOTS = HERE / "shots"; SHOTS.mkdir(exist_ok=True)
VOW = json.load(open(HERE / "vowels.json"))
A_a = area_profile(VOW["a"]["params"])
A_i = area_profile(VOW["i"]["params"])
results = {}
ok_all = True

def bar(name, cond, detail):
    global ok_all
    ok_all = ok_all and bool(cond)
    results[name] = {"pass": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + " | " + detail, flush=True)

def rms(x, a, b):
    return float(np.sqrt(np.mean(x[int(a * FS_OUT):int(b * FS_OUT)] ** 2)))

def psd(x):
    return welch(x, FS_OUT, nperseg=4096)

def centroid_peak(x):
    f, P = psd(x)
    m = (f >= 1000) & (f <= 16000)
    c = float(np.sum(f[m] * P[m]) / np.sum(P[m]))
    mag = 10 * np.log10(P + 1e-15)
    ms = np.convolve(mag, np.ones(15) / 15, mode="same")
    pk, _ = find_peaks(ms, prominence=8, distance=20)
    cand = [float(f[i]) for i in pk if 1500 < f[i] < 16000]
    return c, (cand[0] if cand else float(f[m][np.argmax(ms[m])]))

# ---------- C1: fricative centres ----------
FRICS = {"s": (41, 0.04, 1.0, False), "sh": (36, 0.16, 1.6, True), "f": (43, 0.35, 0.7, False)}
fric_audio = {}
cents = {}
for name, (site, ac, w, rnd) in FRICS.items():
    A = front_channel(constrict(A_a, site, ac, w), site)
    if rnd:
        A = lip_round(A, 0.3, 5)
    aud, _ = render_seq([dict(dur=0.5, target=A, source="dc", turb="constriction",
                              constriction=(site, ac), tau=0.01)])
    fric_audio[name] = aud
    c, pk = centroid_peak(aud[int(0.15 * FS_OUT):int(0.45 * FS_OUT)])
    cents[name] = (c, pk)
    write_wav(HERE / f"fric_{name}.wav", aud)
    print(f"  {name}: centroid={c:.0f} peak={pk:.0f}", flush=True)
bar("C1-order", cents["s"][0] > cents["sh"][0] > cents["f"][0],
    f"centroids s={cents['s'][0]:.0f} sh={cents['sh'][0]:.0f} f={cents['f'][0]:.0f}")
# stretch plant: /s/ constriction 4 sites back
A_st = front_channel(constrict(A_a, 37, 0.04, 1.0), 37)
aud_st, _ = render_seq([dict(dur=0.5, target=A_st, source="dc", turb="constriction",
                             constriction=(37, 0.04), tau=0.01)])
_, pk_st = centroid_peak(aud_st[int(0.15 * FS_OUT):int(0.45 * FS_OUT)])
fall = 1 - pk_st / cents["s"][1]
bar("C1-stretch", fall >= 0.10, f"s peak {cents['s'][1]:.0f} -> {pk_st:.0f} (fall {fall*100:.1f}%)")
# cheat plant: fixed bandpass noise at s peak does not move
rng = np.random.default_rng(3)
noise = rng.standard_normal(FS_OUT)
sos = butter(4, [cents["s"][1] * 0.7, cents["s"][1] * 1.4], btype="bandpass", fs=FS_OUT, output="sos")
cheat = sosfilt(sos, noise)
_, pk_ch = centroid_peak(cheat)
bar("C1-cheat-plant", abs(pk_ch / cents["s"][1] - 1) < 0.35,
    f"cheat peak={pk_ch:.0f} fixed by construction (no geometry to stretch)")
# voiced fricative /z/
A_z = front_channel(constrict(A_a, 41, 0.04, 1.0), 41)
aud_z, _ = render_seq([dict(dur=0.5, target=A_z, source="voice", turb="constriction",
                            constriction=(41, 0.04), tau=0.01)])
write_wav(HERE / "fric_z.wav", aud_z)
cz, _ = centroid_peak(aud_z[int(0.15 * FS_OUT):int(0.45 * FS_OUT)])
print(f"  z: centroid={cz:.0f} (voiced fricative rendered)", flush=True)

# ---------- C2: plosives ----------
PLOS = {"p": (43, 0.010), "t": (41, 0.016), "k": (33, 0.040)}
vots = {}
burst_cents = {}
cv_audio = {}
for name, (site, tau) in PLOS.items():
    A_c = closure_area(A_a, site)
    segs = [dict(dur=0.12, target=A_c, source="dc", tau=0.008),
            dict(dur=0.38, target=A_a, source="voice", release_site=site, tau=tau)]
    aud, info = render_seq(segs)
    cv_audio[name + "a"] = aud
    write_wav(HERE / f"cv_{name}a.wav", aud)
    vots[name] = info["vot"].get("vot_ms")
    burst = max(rms(aud, 0.12 + i * 0.0025, 0.125 + i * 0.0025) for i in range(12))
    clo = rms(aud, 0.07, 0.115)
    db = 20 * np.log10(clo / burst)
    # burst spectral centroid (first 10 ms after release)
    bc, _ = centroid_peak(aud[int(0.12 * FS_OUT):int(0.13 * FS_OUT)])
    burst_cents[name] = bc
    bar(f"C2-{name}-silence", db < -35, f"closure/burst = {db:.1f} dB, VOT={vots[name]}")
bar("C2-vot-order", vots["k"] > vots["t"] > vots["p"] and min(vots.values()) >= 5,
    f"VOT k={vots['k']:.1f} t={vots['t']:.1f} p={vots['p']:.1f} ms")
bar("C2-burst-cue", burst_cents["t"] > burst_cents["k"],
    f"burst centroid t={burst_cents['t']:.0f} k={burst_cents['k']:.0f} p={burst_cents['p']:.0f}")
# voiced plosives
for name, site in [("b", 43), ("d", 41), ("g", 33)]:
    A_c = closure_area(A_a, site)
    segs = [dict(dur=0.12, target=A_c, source="voice", tau=0.008),
            dict(dur=0.38, target=A_a, source="voice", release_site=site, tau=0.012)]
    aud, info = render_seq(segs)
    cv_audio[name + "a"] = aud
    write_wav(HERE / f"cv_{name}a.wav", aud)
    print(f"  {name}a rendered, VOT={info['vot'].get('vot_ms')}", flush=True)

# ---------- C3: nasals ----------
def band_e(x, a, b):
    f, P = psd(x)
    m = (f >= a) & (f <= b)
    return float(np.sum(P[m]))

notches = {}
for name, site in [("m", 43), ("n", 41)]:
    A_c = closure_area(A_a, site)
    if name == "n":
        A_c = A_c.copy(); A_c[34:41] *= 0.35  # tongue body fills side cavity
    segs = [dict(dur=0.25, target=A_c, source="voice", velum=1, gv=0.2, tau=0.01),
            dict(dur=0.35, target=A_a, source="voice", velum=0, tau=0.03)]
    aud, _ = render_seq(segs)
    cv_audio[name + "a"] = aud
    write_wav(HERE / f"nas_{name}a.wav", aud)
    mur = aud[int(0.10 * FS_OUT):int(0.22 * FS_OUT)]
    vow = aud[int(0.40 * FS_OUT):int(0.55 * FS_OUT)]
    f, P = psd(mur)
    mag = 10 * np.log10(P + 1e-15)
    ms = np.convolve(mag, np.ones(21) / 21, mode="same")
    m = (f >= 150) & (f <= 400)
    pk = float(f[m][np.argmax(ms[m])])
    supp = 10 * np.log10(band_e(vow, 800, 2500) / band_e(mur, 800, 2500))
    bar(f"C3-{name}-murmur", 150 <= pk <= 400 and supp >= 10,
        f"murmur peak={pk:.0f} Hz, oral suppression={supp:.1f} dB")
    # probe transfer for anti-formant notch
    audp, infop = render_seq([dict(dur=0.6, target=A_c, source="noise", velum=1, gv=0.2, tau=0.01)],
                             load_free=True, record_input=True)
    f, Po = psd(audp[int(0.2 * FS_OUT):])
    _, Pi = psd(infop["input"][int(0.2 * FS_OUT):])
    H = 10 * np.log10(Po / (Pi + 1e-15) + 1e-15)
    Hs = np.convolve(H, np.ones(21) / 21, mode="same")
    m = (f >= 400) & (f <= 2500)
    fb, Hb = f[m], Hs[m]
    mins, props = find_peaks(-Hb, prominence=3.0)
    if len(mins):
        j = mins[np.argmax(props["prominences"])]
        notches[name] = float(fb[j])
    else:
        notches[name] = float(fb[np.argmin(Hb)])
    print(f"  {name} notch={notches[name]:.0f} Hz", flush=True)
bar("C3-notch-order", notches["m"] < notches["n"],
    f"notch m={notches['m']:.0f} < n={notches['n']:.0f} Hz (side-cavity length)")

# ---------- C4: coarticulation + undershoot ----------
def cv_render(kind, tau=0.040):
    if kind == "si":
        A_c = front_channel(constrict(A_i, 41, 0.04, 1.0), 41)
        segs = [dict(dur=0.15, target=A_c, source="dc", turb="constriction",
                     constriction=(41, 0.04), tau=0.01),
                dict(dur=0.35, target=A_i, source="voice", tau=tau)]
    else:  # mi
        A_c = closure_area(A_i, 43)
        segs = [dict(dur=0.15, target=A_c, source="voice", velum=1, gv=0.2, tau=0.01),
                dict(dur=0.35, target=A_i, source="voice", velum=0, tau=tau)]
    return render_seq(segs)

aud_sa, info_sa = cv_render("si")
aud_ma, info_ma = cv_render("mi")
write_wav(HERE / "syl_si.wav", aud_sa)
write_wav(HERE / "syl_mi.wav", aud_ma)
def f2_at(info, t):
    ts = np.array(info["times"]); f2 = info["F2geo"]
    j = int(np.argmin(np.abs(ts - t)))
    return f2[j]
d_f2 = abs(f2_at(info_sa, 0.18) - f2_at(info_ma, 0.18))
bar("C4-context", d_f2 >= 80,
    f"F2 at onset+30ms (/i/): after /s/ {f2_at(info_sa,0.18):.0f} vs after /m/ {f2_at(info_ma,0.18):.0f} (diff {d_f2:.0f} Hz)")

def aia(dwell, tau=0.040):
    segs = [dict(dur=0.25, target=A_a, source="voice", tau=tau),
            dict(dur=dwell, target=A_i, source="voice", tau=tau),
            dict(dur=0.25, target=A_a, source="voice", tau=tau)]
    aud, info = render_seq(segs)
    f2 = [x for x in info["F2geo"] if x]
    base = f2_at(info, 0.24)
    exc = max(f2) - base
    return aud, exc

aud_slow, exc_slow = aia(0.25)
aud_fast, exc_fast = aia(0.08)
write_wav(HERE / "aia_slow.wav", aud_slow)
write_wav(HERE / "aia_fast.wav", aud_fast)
ratio = exc_fast / exc_slow
bar("C4-undershoot", ratio < 0.85,
    f"F2 excursion slow={exc_slow:.0f} fast={exc_fast:.0f} ratio={ratio:.2f}")
# plant: instant jumps
_, info_sa0 = cv_render("si", tau=0.001)
_, info_ma0 = cv_render("mi", tau=0.001)
d0 = abs(f2_at(info_sa0, 0.18) - f2_at(info_ma0, 0.18))
_, exc_slow0 = aia(0.25, tau=0.001)
_, exc_fast0 = aia(0.08, tau=0.001)
r0 = exc_fast0 / exc_slow0
bar("C4-plant", d0 < 20 and r0 >= 0.95,
    f"instant-jump plant: context diff={d0:.0f} Hz, excursion ratio={r0:.2f}")

# ---------- C5: feedback ----------
A_b = closure_area(A_a, 43)
ratios = {}
pbacks = {}
for fb in [True, False]:
    segs = [dict(dur=0.2, target=A_a, source="voice"),
            dict(dur=0.4, target=A_b, source="voice", tau=0.01),
            dict(dur=0.3, target=A_a, source="voice", release_site=43, tau=0.01)]
    aud, info = render_seq(segs, feedback=fb, record_input=True)
    write_wav(HERE / f"aba_feedback_{'on' if fb else 'off'}.wav", aud)
    ts = np.array(info["times"])
    flow = info["input"]
    early = rms(flow, 0.16, 0.19)  # pre-closure vowel flow reference
    late = rms(flow, 0.55, 0.58)
    ratios[fb] = float(late / early)
    pb = np.array(info["Pback"])
    pbacks[fb] = (float(pb[(ts >= 0.1) & (ts < 0.18)].mean()),
                  float(pb[(ts >= 0.53) & (ts < 0.59)].mean()))
    print(f"  fb={fb} flow decay ratio={ratios[fb]:.3f} Pback {pbacks[fb]}", flush=True)
bar("C5-decay", ratios[True] < 0.6, f"feedback-on flow ratio={ratios[True]:.3f}")
bar("C5-contribution", ratios[False] - ratios[True] >= 0.25,
    f"off={ratios[False]:.3f} on={ratios[True]:.3f} diff={ratios[False]-ratios[True]:.3f}")
bar("C5-pressure", pbacks[True][1] > pbacks[True][0] and pbacks[False][1] > pbacks[False][0],
    f"Pback rises both: on {pbacks[True][0]:.4f}->{pbacks[True][1]:.4f}, off {pbacks[False][0]:.4f}->{pbacks[False][1]:.4f}")

# ---------- C6: syllables + word ----------
def track_formants(x, t_mid):
    # LPC tracker (mined procedure): order 18 at 11.025 kHz
    seg = x[int((t_mid - 0.025) * FS_OUT):int((t_mid + 0.025) * FS_OUT)]
    fs = 11025
    seg = resample_poly(seg, 1, 4)
    seg = seg * np.hanning(len(seg))
    seg = np.append(seg[0], seg[1:] - 0.97 * seg[:-1])
    order = 18
    R = np.correlate(seg, seg, "full")[len(seg) - 1:len(seg) + order]
    a = np.array([1.0]); E = R[0]
    for i in range(1, order + 1):
        lam = -(R[i] + np.sum(a[1:i] * R[i - 1:0:-1])) / E
        old = a.copy(); a = np.append(a, 0.0)
        a[1:i] = old[1:i] + lam * old[i - 1:0:-1]; a[i] = lam
        E *= (1 - lam * lam)
    cand = []
    for r in np.roots(a):
        if np.imag(r) <= 0:
            continue
        f = np.arctan2(np.imag(r), np.real(r)) * fs / (2 * np.pi)
        bw = -np.log(abs(r)) * fs / np.pi
        if 90 < f < 4000 and bw < 700:
            cand.append((float(f), float(bw)))
    cand.sort()
    inband = [(f, bw) for f, bw in cand if 150 <= f <= 1000]
    F1 = min(inband, key=lambda z: z[1])[0] if inband else None
    F2 = next((f for f, bw in cand if F1 and f >= F1 + 200), None)
    return F1, F2

SYL = {}
# sa, ma already rendered; add sha, fa
for name, (site, ac, w, rnd) in [("sha", (36, 0.16, 1.6, True)), ("fa", (43, 0.35, 0.7, False))]:
    A_c = front_channel(constrict(A_a, site, ac, w), site)
    if rnd:
        A_c = lip_round(A_c, 0.3, 5)
    segs = [dict(dur=0.15, target=A_c, source="dc", turb="constriction",
                 constriction=(site, ac), tau=0.01),
            dict(dur=0.35, target=A_a, source="voice", tau=0.04)]
    aud, _ = render_seq(segs)
    write_wav(HERE / f"syl_{name}.wav", aud)
    cv_audio[name] = aud
# /sa/ and /ma/ for the syllable set (C4 used /si/ /mi/)
A_s6 = front_channel(constrict(A_a, 41, 0.04, 1.0), 41)
aud_sa6, _ = render_seq([dict(dur=0.15, target=A_s6, source="dc", turb="constriction",
                              constriction=(41, 0.04), tau=0.01),
                         dict(dur=0.35, target=A_a, source="voice", tau=0.04)])
write_wav(HERE / "syl_sa.wav", aud_sa6)
A_m6 = closure_area(A_a, 43)
aud_ma6, _ = render_seq([dict(dur=0.15, target=A_m6, source="voice", velum=1, gv=0.2, tau=0.01),
                         dict(dur=0.35, target=A_a, source="voice", velum=0, tau=0.04)])
write_wav(HERE / "syl_ma.wav", aud_ma6)
SYL = {"sa": aud_sa6, "sha": cv_audio["sha"], "fa": cv_audio["fa"],
       "pa": cv_audio["pa"], "ta": cv_audio["ta"], "ka": cv_audio["ka"],
       "ma": aud_ma6, "na": cv_audio["na"]}
manner = {"sa": "frication", "sha": "frication", "fa": "frication",
          "pa": "closure", "ta": "closure", "ka": "closure",
          "ma": "murmur", "na": "murmur"}
for name, aud in SYL.items():
    t_mid = {"sa": 0.325, "sha": 0.325, "fa": 0.325, "ma": 0.325, "na": 0.425}.get(name, 0.32)
    F1, F2 = track_formants(aud, t_mid)
    okf = F1 and F2 and abs(F1 - 730) / 730 <= 0.15 and abs(F2 - 1090) / 1090 <= 0.15
    # manner classification (declared rules)
    cseg = aud[int(0.04 * FS_OUT):int(0.11 * FS_OUT)]
    vseg = aud[int(0.3 * FS_OUT):int(0.4 * FS_OUT)]
    f_c, P_c = psd(cseg)
    m_c = (f_c >= 100) & (f_c <= 16000)
    fr = float(np.sum(f_c[m_c] * P_c[m_c]) / np.sum(P_c[m_c]))  # full-band centroid
    clo_db = 20 * np.log10(rms(aud, 0.085, 0.115) / max(rms(aud, 0.3, 0.4), 1e-12))
    f, P = psd(cseg)
    mag = 10 * np.log10(P + 1e-15)
    ms = np.convolve(mag, np.ones(21) / 21, mode="same")
    m = (f >= 150) & (f <= 400)
    pk = float(f[m][np.argmax(ms[m])])
    supp = 10 * np.log10(band_e(vseg, 800, 2500) / max(band_e(cseg, 800, 2500), 1e-15))
    # voicing test for murmur: autocorrelation peak at pitch lags
    ac = np.correlate(cseg, cseg, "full")[len(cseg) - 1:]
    ac = ac / max(ac[0], 1e-15)
    lo, hi = int(0.004 * FS_OUT), int(0.012 * FS_OUT)
    voiced = float(np.max(ac[lo:hi])) > 0.5 if len(ac) > hi else False
    if 150 <= pk <= 400 and supp >= 10 and voiced:
        cls = "murmur"
    elif clo_db < -28:
        cls = "closure"
    elif fr > 2000:
        cls = "frication"
    else:
        cls = f"unclassified(centroid={fr:.0f},clo={clo_db:.0f},pk={pk:.0f},supp={supp:.0f})"
    bar(f"C6-{name}", okf and cls == manner[name],
        f"F1={F1} F2={F2} manner={cls} (want {manner[name]})")
# word /sama/
A_s = front_channel(constrict(A_a, 41, 0.04, 1.0), 41)
segs = [dict(dur=0.12, target=A_s, source="dc", turb="constriction", constriction=(41, 0.04), tau=0.01),
        dict(dur=0.18, target=A_a, source="voice", tau=0.04),
        dict(dur=0.12, target=A_b, source="voice", velum=1, gv=0.2, tau=0.015),
        dict(dur=0.25, target=A_a, source="voice", velum=0, tau=0.03)]
aud_w, _ = render_seq(segs)
write_wav(HERE / "word_sama.wav", aud_w)
print("word /sama/ rendered", flush=True)

# ---------- spectrograms ----------
fig, axes = plt.subplots(2, 4, figsize=(14, 6))
for ax, (name, aud) in zip(axes.flat, SYL.items()):
    ax.specgram(aud, Fs=FS_OUT, NFFT=512, noverlap=384, cmap="viridis", vmin=-90, vmax=-20)
    ax.set_ylim(0, 8000); ax.set_title(f"/{name}/")
fig.suptitle("Syllables: consonant procedure + vowel geometry (context and history in the tract state)")
fig.tight_layout()
fig.savefig(SHOTS / "consonants.png", dpi=110)
plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
for info, lab in [(info_sa, "after /s/ (into /i/)"), (info_ma, "after /m/ (into /i/)")]:
    axes[0].plot(info["times"], info["F2geo"], label=lab)
axes[0].axvline(0.15, color="gray", ls="--")
axes[0].set_xlabel("s"); axes[0].set_ylabel("F2 geometry reading (Hz)")
axes[0].set_title("C4: same /i/ target, different history"); axes[0].legend()
axes[1].specgram(aud_fast, Fs=FS_OUT, NFFT=512, noverlap=384, cmap="viridis", vmin=-90, vmax=-20)
axes[1].set_ylim(0, 4000); axes[1].set_title("fast /aia/ (undershoot)")
fig.tight_layout()
fig.savefig(SHOTS / "coartic.png", dpi=110)
plt.close(fig)

json.dump(results, open(HERE / "results2.json", "w"), indent=1)
print("ALL PASS" if ok_all else "SOME BARS FAILED")
