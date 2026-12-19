"""AV-LAB: codebook-of-propagations codec (DDCM evolved in PL/RATE terms).

Procedure mined from DDCM/Turbo-DDCM/H-DDCM, re-derived in lab terms:
- Shared dictionary: randomized Hadamard basis (Rademacher diagonal from a
  shared seed). Implicit: atoms synthesized by FWHT, never materialized as
  a dense Gaussian codebook (H-DDCM's O(d log d) / O(d) move).
- Shared medium (loaded history): an atom injected at step t propagates
  through diffusion+vent for the remaining steps. Early atoms arrive
  smooth (they have propagated longest), late atoms arrive sharp. The
  medium state is the loaded history; the schedule is propagation time.
- Encoder: at each step, project the residual onto the dictionary
  (one FWHT), take top-M by |correlation| (optimal thresholding for an
  exactly orthogonal basis), transmit subset rank + signs (Turbo-DDCM
  combinatorial coding). LS variant also sends 4-bit coefficients.
- Decoder: replay the same medium with the same seed and indices.
- Caption-analog: coarse block means, transmitted and priced.
- Video: medium state carries across frames (history ON) or resets (OFF).
"""
import math
import numpy as np
from fractions import Fraction

D = 1024
T = 16
ALPHA = 0.25          # drag: diffusion mix per medium application
SIG0, SIG1 = 0.30, 0.02
SIGMAS = np.geomspace(SIG0, SIG1, T)


def fwht(x):
    """Fast Walsh-Hadamard transform (unnormalized), d power of two."""
    x = np.array(x, dtype=float).copy()
    n = len(x)
    h = 1
    while h < n:
        x = x.reshape(-1, 2 * h)
        a = x[:, :h].copy()
        b = x[:, h:].copy()
        x[:, :h] = a + b
        x[:, h:] = a - b
        x = x.reshape(n)
        h *= 2
    return x


def rademacher(seed, d=D):
    rng = np.random.default_rng(seed)
    return rng.choice([-1.0, 1.0], size=d)


def project(residual, diag):
    """Correlations of residual with every dictionary atom (normalized)."""
    return fwht(residual * diag) / math.sqrt(len(residual))


def synthesize(indices, signs, diag, coeffs=None):
    """Sum of signed dictionary atoms. Atoms carry Gaussian scale: a DDCM
    noise vector has norm sqrt(d) (each coordinate O(1)), so the normalized
    signed sum is scaled by sqrt(d). v1 omitted this and starved the
    magnitude budget (sum sigma_t ~ 1.9 vs residual norm ~ 9.6)."""
    d = len(diag)
    spec = np.zeros(d)
    if coeffs is None:
        spec[indices] = signs / math.sqrt(len(indices)) if len(indices) else 0.0
    else:
        spec[indices] = coeffs
    return fwht(spec) / math.sqrt(d) * diag * math.sqrt(d)


def diffuse_1d(x, alpha=ALPHA):
    y = x.copy()
    y[1:-1] = (1 - alpha) * x[1:-1] + alpha * 0.5 * (x[:-2] + x[2:])
    y[0] = (1 - alpha) * x[0] + alpha * x[1]
    y[-1] = (1 - alpha) * x[-1] + alpha * x[-2]
    return y


def diffuse_2d(frame, alpha=ALPHA):
    f = frame.reshape(32, 32)
    y = f.copy()
    y[1:-1, 1:-1] = (1 - alpha) * f[1:-1, 1:-1] + alpha * 0.25 * (
        f[:-2, 1:-1] + f[2:, 1:-1] + f[1:-1, :-2] + f[1:-1, 2:])
    return y.reshape(-1)


def propagate(atom_vec, steps, cut, alpha=ALPHA, lam=0.0, prior=None):
    """Push an injected atom through the medium for `steps` applications.
    Vent: leak toward prior (lambda per application)."""
    x = atom_vec.copy()
    diff = diffuse_1d if cut == "audio" else diffuse_2d
    for _ in range(steps):
        x = diff(x, alpha)
        if lam > 0 and prior is not None:
            x = (1 - lam) * x + lam * prior
    return x


def caption_of(target, cut):
    """Coarse block means, 8-bit quantized. Returns (prior_vec, bits)."""
    if cut == "audio":
        blocks = target.reshape(16, D // 16).mean(axis=1)
        q = np.round((blocks + 1) / 2 * 255) / 255 * 2 - 1
        prior = np.repeat(q, D // 16)
        return prior, 16 * 8
    f = target.reshape(4, 8, 4, 8).mean(axis=(1, 3))
    q = np.round(f * 255) / 255
    prior = np.repeat(np.repeat(q, 8, axis=0), 8, axis=1).reshape(-1)
    return prior, 16 * 8


def encode(target, cut, M, seed=7, history=True, lam=0.0, ls=False,
           steps=None, prior_override=None, carry_in=None):
    """Returns (code dict, reconstruction, bits_counted_by_codec)."""
    diag = rademacher(seed)
    prior, cap_bits = caption_of(target, cut)
    if prior_override is not None:
        prior = prior_override
    recon = prior.copy() if carry_in is None else carry_in.copy()
    if carry_in is not None:
        recon = 0.5 * recon + 0.5 * prior
    active = list(range(T)) if steps is None else steps
    code = {"steps": {}, "caption_bits": cap_bits, "M": M, "ls": ls}
    bits = cap_bits
    for t in active:
        residual = target - recon
        corr = project(residual, diag)
        idx = np.argsort(-np.abs(corr))[:M]
        signs = np.sign(corr[idx])
        signs[signs == 0] = 1.0
        if ls:
            raw = corr[idx] / SIGMAS[t]
            q = np.clip(np.round(raw * 4), -8, 7) / 4.0
            contrib = SIGMAS[t] * synthesize(idx, signs, diag, coeffs=q)
            code["steps"][t] = (idx.tolist(), signs.tolist(), q.tolist())
            bits += subset_bits(D, M) + M + 4 * M
        else:
            contrib = SIGMAS[t] * synthesize(idx, signs, diag)
            code["steps"][t] = (idx.tolist(), signs.tolist(), None)
            bits += subset_bits(D, M) + M
        if history:
            contrib = propagate(contrib, T - 1 - t, cut)
        recon = recon + contrib
        if lam > 0:   # vent: state leaks toward caption prior once per step
            recon = (1 - lam) * recon + lam * prior
    return code, recon, bits


def decode(code, cut, seed=7, history=True, lam=0.0, alpha=ALPHA,
           prior=None, carry_in=None, shuffle=False):
    diag = rademacher(seed)
    recon = prior.copy() if carry_in is None else 0.5 * carry_in + 0.5 * prior
    items = sorted(code["steps"].items())
    if shuffle:
        items = [(t, code["steps"][s]) for (t, _), (s, _) in
                 zip(items, reversed(items))]
    for t, (idx, signs, q) in items:
        idx = np.array(idx); signs = np.array(signs)
        if q is not None:
            contrib = SIGMAS[t] * synthesize(idx, signs, diag,
                                             coeffs=np.array(q))
        else:
            contrib = SIGMAS[t] * synthesize(idx, signs, diag)
        if history:
            contrib = propagate(contrib, T - 1 - t, cut, alpha=alpha)
        recon = recon + contrib
        if lam > 0:
            recon = (1 - lam) * recon + lam * prior
    return recon


def subset_bits(K, M):
    """ceil(log2 C(K,M)) computed exactly with integers."""
    c = math.comb(K, M)
    return (c - 1).bit_length()


def twin_bits(M, ls=False, caption_bits=128, n_steps=T, n_frames=1):
    """Exact independent accounting twin."""
    per = subset_bits(D, M) + M + (4 * M if ls else 0)
    return n_frames * (caption_bits + per * n_steps)


def carrier_pricing():
    """C2: exact Fraction pricing of Chai's 930x cut with model charged."""
    h264 = Fraction(48, 10) * 10**6       # 4.8 MB
    code = Fraction(5116)                  # bytes, Chai blog
    out = {}
    for gb in (2, 10, 30):
        model = Fraction(gb * 10**9)
        breakeven = model / (h264 - code)  # clips
        ratio_n1 = h264 / (code + model)
        out[gb] = {"breakeven_clips": breakeven, "ratio_at_N1": ratio_n1}
    out["index_only_ratio"] = h264 / code
    return out


# ---------- targets ----------
def audio_targets():
    n = np.arange(D)
    vowel = (0.6 * np.sin(2 * np.pi * 8 * n / D) +
             0.3 * np.sin(2 * np.pi * 24 * n / D) +
             0.15 * np.sin(2 * np.pi * 40 * n / D)) * np.hanning(D)
    vowel[700:716] += np.linspace(0.9, 0.0, 16)   # transient click
    chirp = 0.7 * np.sin(2 * np.pi * (4 * n / D + 60 * (n / D) ** 2))
    return {"vowel_transient": vowel, "chirp": chirp}


def video_target(n_frames=16):
    frames = []
    yy, xx = np.mgrid[0:32, 0:32]
    bg = 0.25 + 0.3 * xx / 32
    for f in range(n_frames):
        cx, cy = 6 + f * 1.3, 16 + 6 * np.sin(f / 3)
        disc = ((xx - cx) ** 2 + (yy - cy) ** 2) < 16
        frame = bg.copy()
        frame[4:28, 26:29] = 0.85          # static bar
        frame[disc] = 0.95
        frames.append(frame.reshape(-1))
    return frames


def encode_video(frames, M, history=True, seed=7, ls=False, steps=None):
    total_bits, recons, carry = 0, [], None
    for fr in frames:
        code, recon, bits = encode(fr, "video", M, seed=seed,
                                   history=history, ls=ls, steps=steps,
                                   carry_in=carry if history else None)
        total_bits += bits
        recons.append(recon)
        carry = recon
    return recons, total_bits


# ---------- metrics (two routes where it matters) ----------
def psnr(a, b, peak=1.0):
    mse = float(np.mean((a - b) ** 2))
    return 99.0 if mse == 0 else 10 * math.log10(peak * peak / mse)


def corr_manual(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def smoothed_corr(a, b, cut):
    sa = propagate(a, 6, cut); sb = propagate(b, 6, cut)
    return corr_manual(sa, sb)


def temporal_rmse(frames):
    return float(np.sqrt(np.mean([(frames[i + 1] - frames[i]) ** 2
                                  for i in range(len(frames) - 1)])))
