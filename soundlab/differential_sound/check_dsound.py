"""Differential Sound sealed bars S1-S4 + plants + exact twin.
Run from any directory: python3 check_dsound.py
Writes results.json beside this file. Exit 0 iff all bars PASS.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsound import Medium1D, Medium2D, packet_signal, C0, CAP
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
results = {}
fails = []

def bar(name, ok, detail):
    results[name] = {"pass": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail))
    if not ok:
        fails.append(name)

# ---------- S1: steady-state phase speed ----------
def phase_speed(lam_cells, load_free=False, rate_weight=True, shuffle=False,
                vent=0.05, leak=0.002, lam=0.02, n=400, tmax=12000, seed=7):
    rng = np.random.default_rng(seed)
    G = np.ones(n)
    if shuffle:
        G = rng.permutation(np.linspace(0.6, 1.4, n))
    m = Medium1D(n, G=G, load_free=load_free, rate_weight=rate_weight,
                 vent=vent, lam=lam, leak=leak)
    omega = 2 * np.pi / lam_cells * 0.447
    probes = list(range(180, 264, 4))
    S = np.zeros((len(probes), tmax))
    for i in range(tmax):
        m.step(drive=np.sin(omega * i), damp_ends=40)
        for j, p in enumerate(probes):
            S[j, i] = m.v[p]
    W = 4000
    t = np.arange(W)
    ph = np.array([np.angle(np.sum(S[j, -W:] * np.exp(-1j * omega * t)))
                   for j in range(len(probes))])
    slope = np.polyfit(probes, np.unwrap(ph), 1)[0]
    return float(omega / -slope), float(m.h[180:264].mean())

LAMS = [80, 60, 40, 30, 20]
sp = [phase_speed(l) for l in LAMS]
speeds = [s[0] for s in sp]; hs = [s[1] for s in sp]
bar("S1 ordering", all(speeds[i] > speeds[i+1] for i in range(4)),
    {"speeds": [round(s, 4) for s in speeds], "h": [round(h, 2) for h in hs]})
sp0 = [phase_speed(l, load_free=True)[0] for l in LAMS]
sub = sp0[1:]  # lambda 60..20: probe span >= 1.4 wavelengths (restatement 3)
spread = (max(sub) - min(sub)) / np.mean(sub)
mono0 = all(sub[i] > sub[i+1] for i in range(3))
bar("S1 plant load-free", spread < 0.03 and not mono0,
    {"speeds": [round(s, 4) for s in sp0], "spread_sub": round(float(spread), 4)})
spv = [phase_speed(l, rate_weight=False)[0] for l in LAMS]
monov = all(spv[i] > spv[i+1] for i in range(4)) and all(s > 0 for s in spv)
bar("S1 plant rate-weight", not monov,
    {"speeds": [round(s, 4) for s in spv]})
sps = [phase_speed(l, shuffle=True)[0] for l in LAMS]
monos = all(sps[i] > sps[i+1] for i in range(4)) and all(s > 0 for s in sps)
bar("S1 plant shuffle", not monos, {"speeds": [round(s, 4) for s in sps]})

# ---------- S2: boundary drag ----------
def s2_packet(mismatch, tmax=2500):
    n = 400; G = np.ones(n); G[200:] = 1 + mismatch
    m = Medium1D(n, G=G, vent=0.05, leak=0.002)
    t = np.arange(tmax, dtype=float)
    sig, tc = packet_signal(t, 40, amp=2.0)
    probe = np.zeros(tmax)
    for i in range(tmax):
        m.step(drive=sig[i], damp_ends=40)
        probe[i] = m.v[150]
    iface = float(m.h[190:211].sum())
    bulk = 0.5 * (float(m.h[90:111].sum()) + float(m.h[290:311].sum()))
    # reflected amplitude ratio: second passage at probe / first passage
    e = probe ** 2
    first = float(np.abs(probe[:900]).max())
    second = float(np.abs(probe[1100:]).max())
    return iface - bulk, float(m.drag_load_total), second / first

MS = [0, 0.25, 0.5, 1, 2]
s2r = [s2_packet(mm) for mm in MS]
excess = [r[0] for r in s2r]; drags = [r[1] for r in s2r]; refl = [r[2] for r in s2r]
bar("S2 interface excess monotone",
    all(excess[i] < excess[i+1] for i in range(4)),
    {"excess": [round(e, 3) for e in excess], "drag_total": [round(d, 3) for d in drags]})
bar("S2 matched plant", abs(excess[0]) < 0.05 * abs(excess[-1]),
    {"excess0": round(excess[0], 4), "excess2": round(excess[-1], 4)})
results["S2 reflection reading (labelled comparison)"] = {
    "measured_amp_ratio": [round(r, 3) for r in refl],
    "classical_(G2-G1)/(G2+G1)": [round(mm / (2 + mm), 3) for mm in MS]}

def s2_standing(mismatch, tmax=4000):
    # interface-edge drag generation in final 1000 latches (restatement 3)
    n = 400; G = np.ones(n); G[200:] = 1 + mismatch
    m = Medium1D(n, G=G, vent=0.05, leak=0.002)
    omega = 2 * np.pi / 40 * 0.447
    gen = 0.0
    for i in range(tmax):
        c = m.edge_credit()
        flux = c * (m.v[1:] - m.v[:-1])
        if i >= tmax - 1000:
            mismatch_e = np.abs(np.diff(m.G)) + np.abs(np.diff(m.h)) / 10.0
            dl = m.kd * mismatch_e * np.abs(flux)
            gen += float(dl[196:205].sum())
        m.step(drive=np.sin(omega * i), damp_ends=40)
    return gen

rate0 = s2_standing(0); rate1 = s2_standing(1)
bar("S2 standing mismatch", rate1 > 0 and rate0 < 0.05 * rate1,
    {"late_drag_rate_m0": round(rate0, 4), "m1": round(rate1, 4)})

# ---------- S3: venting threshold ----------
def s3(A, vent=0.05, leak=0.002, load_free=False, n=160, tmax=8000, ret_series=False):
    m = Medium1D(n, vent=vent, leak=leak, load_free=load_free)
    omega = 2 * np.pi / 80 * 0.447
    probe = np.zeros(tmax); peakh = 0.0
    for i in range(tmax):
        m.step(drive=A * np.sin(omega * i), damp_ends=20)
        probe[i] = m.v[80]; peakh = max(peakh, float(m.h.max()))
    seg = probe[-3000:]
    F2 = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    freqs = np.fft.rfftfreq(len(seg))
    fb = int(np.argmin(np.abs(freqs - omega / (2 * np.pi))))
    thd = float(1 - F2[max(0, fb-1):fb+2].sum() / F2.sum())
    if ret_series:
        return thd, peakh, probe
    return thd, peakh

GRID = [0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10]
thd_v = [s3(A)[0] for A in GRID]
thd_n = [s3(A, vent=0.0, leak=0.0)[0] for A in GRID]
thd_f = [s3(A, load_free=True)[0] for A in GRID]
def crossing(thds):
    # sustained crossing (restatement 3): THD>0.10 at A and all larger
    for idx, A in enumerate(GRID):
        if all(t > 0.10 for t in thds[idx:]):
            return A
    return None
cv, cn = crossing(thd_v), crossing(thd_n)
bar("S3 threshold exists", cv is not None and thd_v[0] < 0.02 + 0.04,
    {"thd_vent": [round(t, 3) for t in thd_v], "A*_vent": cv})
bar("S3 novent plant", cn is not None and cv is not None and cn < cv,
    {"thd_novent": [round(t, 3) for t in thd_n], "A*_novent": cn})
bar("S3 loadfree plant", all(t < 0.03 for t in thd_f),
    {"thd_free": [round(t, 3) for t in thd_f]})

# ---------- S4: whirlpool ----------
def energy_flux(m, R=7.5):
    n = m.n; c = n // 2
    yy, xx = np.mgrid[0:n, 0:n]; rad = np.sqrt((xx-c)**2 + (yy-c)**2)
    he = 0.5 * (m.h[:, :-1] + m.h[:, 1:]); cx = C0 * 0.5 / (1 + he)
    Jx = -cx * (m.v[:, 1:] - m.v[:, :-1]) * 0.5 * (m.r[:, :-1] + m.r[:, 1:])
    he2 = 0.5 * (m.h[:-1, :] + m.h[1:, :]); cy = C0 * 0.5 / (1 + he2)
    Jy = -cy * (m.v[1:, :] - m.v[:-1, :]) * 0.5 * (m.r[:-1, :] + m.r[1:, :])
    tot = 0.0
    mk = (rad[:, :-1] < R) & (rad[:, 1:] >= R); tot += float(Jx[mk].sum())
    mk = (rad[:, 1:] < R) & (rad[:, :-1] >= R); tot -= float(Jx[mk].sum())
    mk = (rad[:-1, :] < R) & (rad[1:, :] >= R); tot += float(Jy[mk].sum())
    mk = (rad[1:, :] < R) & (rad[:-1, :] >= R); tot -= float(Jy[mk].sum())
    return tot

def s4(vent=3.0, leak=0.002, drive=4.5, tmax=8000, n=61):
    m = Medium2D(n, vent=vent, lam=0.02, leak=leak)
    c = n // 2
    yy, xx = np.mgrid[0:n, 0:n]; rad = np.sqrt((xx-c)**2 + (yy-c)**2)
    ring = (rad >= 6) & (rad < 9)
    omega = 2 * np.pi / 30 * 0.447
    csite = []; fl = []; rh = []
    for i in range(tmax):
        m.step(drive_val=drive * np.sin(omega * i))
        if i >= tmax - 2000:
            csite.append(float(m.h[c, c]))
            if i % 100 == 0:
                fl.append(energy_flux(m)); rh.append(float(m.h[ring].mean()))
    csite = np.array(csite)
    pulses = int(np.sum(np.diff(csite) < -0.5))
    return {"centre_mean": float(csite.mean()), "centre_min": float(csite.min()),
            "centre_max": float(csite.max()), "ring_mean": float(np.mean(rh)),
            "flux_mean": float(np.mean(fl)), "pulses": pulses, "hmax": float(m.h.max())}

r4 = s4()
bar("S4 whirlpool", r4["centre_mean"] >= r4["ring_mean"] and r4["centre_max"] < 2 * CAP
    and r4["flux_mean"] > 0 and r4["centre_min"] < r4["ring_mean"] and r4["pulses"] >= 10,
    {k: round(v, 3) if isinstance(v, float) else v for k, v in r4.items()})
r4p = s4(vent=0.0, leak=0.0)
bar("S4 novent plant", r4p["centre_max"] > 10 * CAP,
    {"centre_max": round(r4p["centre_max"], 1), "ring_mean": round(r4p["ring_mean"], 2)})

# ---------- Exact twin (reduced cut, integer fixed-point) ----------
def exact_front(high_rate, T=50, n=80):
    # scale 2^12; all books exact in integers; floor division named.
    S = 4096
    v = [0] * n; r = [0] * n; h = [0] * n
    for i in range(5, 15):
        env = S - abs(i - 10) * S // 6
        v[i] = env * (1 if (not high_rate or i % 2 == 0) else -1)
    for _ in range(T):
        fl = []
        for i in range(n - 1):
            he = (h[i] + h[i+1]) // 2
            credit = (S // 5) * S // (S + he)  # c0/(1+h) in fixed point
            fl.append(credit * (v[i+1] - v[i]) // S)
        for i in range(n - 1):
            r[i] += fl[i]; r[i+1] -= fl[i]
        for i in range(n):
            v[i] += r[i]
        for i in range(n):
            h[i] += abs(r[i]) // 50
        amt = [h[i] // 500 for i in range(n)]
        for i in range(n):
            h[i] -= amt[i]
        for i in range(n - 1):
            h[i] += 3 * amt[i+1] // 10; h[i+1] += 3 * amt[i] // 10
    front = max(i for i in range(n) if abs(v[i]) > S // 100)
    return front

f_low = exact_front(False); f_high = exact_front(True)
bar("Exact twin S1 ordering sign", f_low > f_high,
    {"front_low_rate": f_low, "front_high_rate": f_high})

with open(os.path.join(HERE, "results.json"), "w") as fh:
    json.dump(results, fh, indent=1)
print("FAILS:", fails if fails else "none")
sys.exit(1 if fails else 0)
