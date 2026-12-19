"""Articulation Load instrument: mouth trajectory as load, priced
against acoustics (B1) and carried through the Differential Sound
medium (B2). All procedures declared in SEAL.md (commit 357ca5f).
Paths resolve from this file; rerunnable from any directory.
"""
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(os.path.dirname(HERE))          # Baxters-lab/
MOUTH = os.path.join(LAB, "soundlab", "mouth_map")
DSOUND = os.path.join(LAB, "soundlab", "differential_sound")
sys.path.insert(0, DSOUND)
from dsound import Medium1D  # noqa: E402

SEED = 20261217
T_END = 22.5          # face segment, seconds
LATCH_S = 0.010       # 1 latch = 10 ms of articulation time
N_LATCH = int(T_END / LATCH_S)   # 2250
A_DRIVE = 4.0
N_CELLS = 100
PROBE = 50
DAMP = 20
VENT = 0.05
LEAK = 0.002


# ---------------- loading the cut ----------------
def load_cut():
    mrows = list(csv.DictReader(open(os.path.join(MOUTH, "mouth.csv"))))
    arows = list(csv.DictReader(open(os.path.join(MOUTH, "acoustics.csv"))))
    mt = np.array([float(r["t_s"]) for r in mrows])
    ap = np.array([float(r["aperture_norm"]) for r in mrows])
    frontal = np.array([r["frontal"] == "1" for r in mrows])
    at = np.array([float(r["t_s"]) for r in arows])
    rms = np.array([float(r["rms"]) for r in arows])
    f0 = np.array([float(r["f0_hz"]) for r in arows])
    keep = at <= T_END
    return dict(mt=mt, ap=ap, frontal=frontal, at=at[keep],
                rms=rms[keep], f0=f0[keep],
                n_mouth_rows=len(mrows), n_frontal=int(frontal.sum()),
                n_ac_rows=int(keep.sum()))


def aperture_at(cut, times):
    """Linear interpolation from frontal frames only. Returns values
    and a mask: True where a frontal frame lies within 100 ms."""
    ft, fa = cut["mt"][cut["frontal"]], cut["ap"][cut["frontal"]]
    vals = np.interp(times, ft, fa)
    idx = np.searchsorted(ft, times)
    near = np.full(len(times), 1e9)
    for j in (idx - 1, idx):
        ok = (j >= 0) & (j < len(ft))
        d = np.where(ok, np.abs(times - ft[np.clip(j, 0, len(ft) - 1)]), 1e9)
        near = np.minimum(near, d)
    return vals, near <= 0.100


def smooth_centred(x, w):
    if w <= 1:
        return x.copy()
    k = np.ones(w) / w
    return np.convolve(np.pad(x, (w // 2, w - 1 - w // 2), mode="edge"), k,
                       mode="valid")


# ---------------- B1: onset procedure + AUC ----------------
def find_onsets(cut):
    """Sealed onset procedure (SEAL.md). Returns onset times (s),
    thresholds, and the smoothed RMS series."""
    sr = smooth_centred(cut["rms"], 3)               # 30 ms
    t_hi = 0.30 * float(np.percentile(sr, 95))
    t_lo = 0.50 * t_hi
    # Hysteresis arming (SEAL.md restatement 1): arm after 15
    # consecutive samples below T_lo; fire at the next upward T_hi
    # crossing while armed; firing disarms + 300 ms refractory.
    onsets = []
    quiet_run = 0
    armed = False
    refractory_until = -1
    for i, v in enumerate(sr):
        if v < t_lo:
            quiet_run += 1
            if quiet_run >= 15:
                armed = True
        else:
            quiet_run = 0
        if (armed and i > 0 and sr[i - 1] < t_hi <= v
                and i > refractory_until):
            onsets.append(float(cut["at"][i]))
            refractory_until = i + 30                # 300 ms
            armed = False
    return onsets, t_hi, t_lo, sr


def auc_rank(scores, labels):
    """Rank AUC, ties at 0.5. Refuses (None) on single-class labels."""
    pos = scores[labels == 1]
    neg = scores[labels == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    order = np.argsort(np.concatenate([pos, neg]), kind="mergesort")
    ranks = np.empty(len(order), dtype=float)
    vals = np.concatenate([pos, neg])[order]
    r = np.arange(1, len(order) + 1, dtype=float)
    i = 0
    while i < len(vals):                              # tie-average ranks
        j = i
        while j + 1 < len(vals) and vals[j + 1] == vals[i]:
            j += 1
        r[i:j + 1] = r[i:j + 1].mean()
        i = j + 1
    ranks[order] = r
    auc = (ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (
        len(pos) * len(neg))
    return float(auc)


def aperture_feature(cut, times, ap_series=None):
    """x_ap(t): aperture mean over [t-50,t+50]ms minus mean over
    [t-200,t-100]ms. ap_series overrides the aperture source (for
    permutations, given as (times, values) on the mouth grid)."""
    def mean_window(lo, hi):
        grid = np.linspace(lo, hi, 5)
        if ap_series is None:
            v, ok = aperture_at(cut, grid)
        else:
            v = np.interp(grid, ap_series[0], ap_series[1])
            ok = np.ones(len(grid), dtype=bool)
        return v.mean(), ok.all()
    out, ok_all = [], []
    for t in times:
        a, oka = mean_window(t - 0.05, t + 0.05)
        b, okb = mean_window(t - 0.20, t - 0.10)
        out.append(a - b)
        ok_all.append(oka and okb)
    return np.array(out), np.array(ok_all)


def b1_readings(cut):
    onsets, t_hi, t_lo, sr = find_onsets(cut)
    times = np.arange(1.0, 22.0 + 1e-9, 0.05)
    on = np.array(onsets)
    labels = np.array([1 if np.any((on > t + 0.20) & (on <= t + 0.30))
                       else 0 for t in times])
    x_ap, ok = aperture_feature(cut, times)
    x_rms = np.interp(times, cut["at"], sr)
    used = ok
    auc_ap = auc_rank(x_ap[used], labels[used])
    auc_rms = auc_rank(x_rms[used], labels[used])
    # secondary: aperture level vs voicing at +250 ms
    ap_level, _ = aperture_at(cut, times)
    voiced = np.interp(times + 0.25, cut["at"], (cut["f0"] > 0).astype(float))
    auc_voice = auc_rank(ap_level[used], (voiced[used] > 0.5).astype(int))
    # block-permutation null (1.0 s blocks on the mouth grid)
    rng = np.random.default_rng(SEED)
    ft, fa = cut["mt"][cut["frontal"]], cut["ap"][cut["frontal"]]
    block = 30                                        # ~1 s at 30 fps
    nb = len(fa) // block
    blocks = [fa[i * block:(i + 1) * block] for i in range(nb)]
    tail = fa[nb * block:]
    null = []
    for _ in range(500):
        perm = rng.permutation(nb)
        shuffled = np.concatenate([blocks[i] for i in perm] + [tail])
        xs, _ = aperture_feature(cut, times, ap_series=(ft, shuffled))
        a = auc_rank(xs[used], labels[used])
        if a is not None:
            null.append(a)
    null = np.array(null)
    # lag curve for pricing (bar reads the sealed window only)
    lags_ms = list(range(-200, 601, 50))
    curve, band_lo, band_hi = [], [], []
    rng2 = np.random.default_rng(SEED + 1)
    for lag in lags_ms:
        lab = np.array([1 if np.any((on > t + lag / 1000) &
                                     (on <= t + lag / 1000 + 0.10))
                        else 0 for t in times])
        curve.append(auc_rank(x_ap[used], lab[used]))
        ns = []
        for _ in range(100):
            perm = rng2.permutation(nb)
            shuffled = np.concatenate([blocks[i] for i in perm] + [tail])
            xs, _ = aperture_feature(cut, times, ap_series=(ft, shuffled))
            a = auc_rank(xs[used], lab[used])
            if a is not None:
                ns.append(a)
        band_lo.append(float(np.percentile(ns, 5)) if ns else None)
        band_hi.append(float(np.percentile(ns, 95)) if ns else None)
    return dict(onsets=onsets, t_hi=t_hi, t_lo=t_lo,
                n_decision=int(len(times)), n_used=int(used.sum()),
                n_refused=int((~used).sum()),
                n_positive=int(labels[used].sum()),
                auc_ap=auc_ap, auc_rms=auc_rms, auc_voice=auc_voice,
                null_p95=float(np.percentile(null, 95)) if len(null) else None,
                null_mean=float(null.mean()) if len(null) else None,
                n_perms=int(len(null)),
                lags_ms=lags_ms, curve=curve,
                band_lo=band_lo, band_hi=band_hi)


# ---------------- B2/B3: medium runs ----------------
def drive_series(cut, kind="aperture"):
    grid = np.arange(N_LATCH) * LATCH_S
    if kind == "aperture":
        base, _ = aperture_at(cut, grid)
        return A_DRIVE * (base - base.mean()), base
    if kind == "rms":
        base = np.interp(grid, cut["at"], cut["rms"])
        ap_base, _ = aperture_at(cut, grid)
        d = A_DRIVE * (base - base.mean()) / base.std() * ap_base.std()
        return d, base
    raise ValueError(kind)


def run_medium(drive, load_free=False, vent=VENT, leak=LEAK):
    m = Medium1D(N_CELLS, vent=vent, leak=leak, load_free=load_free)
    probe = np.zeros(len(drive))
    h_probe = np.zeros(len(drive))
    for i, d in enumerate(drive):
        m.step(drive=float(d), damp_ends=DAMP)
        probe[i] = m.v[PROBE]
        h_probe[i] = m.h[PROBE]
    return probe, h_probe, m


def envelope(s):
    return smooth_centred(np.abs(s), 10)              # 100 ms


def lag_and_corr(drive_env, probe_env, max_lag=400):
    best_lag, best_c = None, -2.0
    d = drive_env - drive_env.mean()
    for lag in range(max_lag + 1):
        p = probe_env[lag:] - probe_env[lag:].mean()
        dd = d[:len(p)]
        denom = np.sqrt((dd ** 2).sum() * (p ** 2).sum())
        c = float((dd * p).sum() / denom) if denom > 0 else 0.0
        if c > best_c:
            best_c, best_lag = c, lag
    return best_lag, best_c


def total_variation(e):
    return float(np.abs(np.diff(e)).sum())


def medium_readings(cut):
    drive, ap_base = drive_series(cut, "aperture")
    d_env = envelope(drive)
    tv_d = total_variation(d_env)
    out = {"drive_tv": tv_d}
    twins = {}
    for name, kw in [("free", dict(load_free=True)),
                     ("loaded", dict(load_free=False)),
                     ("ventoff", dict(load_free=False, vent=0.0, leak=0.0))]:
        probe, h_probe, _m = run_medium(drive, **kw)
        e = envelope(probe)
        lag, corr = lag_and_corr(d_env, e)
        twins[name] = dict(probe=probe, env=e, lag=lag, corr=corr,
                           smear=total_variation(e) / tv_d,
                           h_probe_mean=float(h_probe.mean()),
                           h_probe_max=float(h_probe.max()),
                           latches=int(len(drive)))
    out["twins"] = twins
    # plants
    rng = np.random.default_rng(SEED)
    d_sample = rng.permutation(drive)
    p_s, _, _ = run_medium(d_sample)
    lag_s, corr_s = lag_and_corr(envelope(d_sample), envelope(p_s))
    out["plant_sample"] = dict(lag=lag_s, corr=corr_s)
    block = 100                                       # 1.0 s at 100 Hz
    nb = len(drive) // block
    blocks = [drive[i * block:(i + 1) * block] for i in range(nb)]
    d_block = np.concatenate([blocks[i] for i in rng.permutation(nb)] +
                             [drive[nb * block:]])
    p_b, _, _ = run_medium(d_block)
    lag_b, corr_b = lag_and_corr(envelope(d_block), envelope(p_b))
    out["plant_block"] = dict(lag=lag_b, corr=corr_b)
    d_rms, _ = drive_series(cut, "rms")
    p_r, h_r, _ = run_medium(d_rms)
    lag_r, corr_r = lag_and_corr(envelope(d_rms), envelope(p_r))
    out["plant_rms"] = dict(lag=lag_r, corr=corr_r,
                            smear=total_variation(envelope(p_r)) /
                            total_variation(envelope(d_rms)),
                            h_probe_mean=float(h_r.mean()))
    out["ap_base"] = ap_base
    out["drive"] = drive
    return out
