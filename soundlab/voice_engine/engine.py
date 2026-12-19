"""Baxter Voice Engine: vocal tract as differential-propagation medium.

Tract: N sites, staggered pressure P / velocity U updates at latch
rate fs_i = c*N/L. Areas A_i set gradient field via edge areas
Ae_i = sqrt(A_i A_{i+1}); Q_i = Ae_i U_i.
Credit_i = 1/(1+h_edge) scales velocity update (loaded history slows
propagation). Loading h += lam*|dP|; drag: area mismatch manufactures
load; venting: leak (3/5 returns to neighbours) + capacity
reconfiguration injecting perturbation; wall loss grows with h;
radiation at lips = derivative of lip outflow.
Source: LF-style glottal flow pulses; source load hs sags F0 and
grows jitter (derived from load, not imported knobs).
Formants emerge from geometry. No resonators placed at targets.
"""
import numpy as np
from scipy.signal import find_peaks, resample_poly

C_CM = 35000.0          # speed of sound cm/s (declared cut parameter)
L_CM = 17.5             # tract length cm (declared cut parameter)
N = 44
FS_I = C_CM * N / L_CM  # 88000 Hz internal latch rate
FS_OUT = 44100

# pattern constants (stipulated, priced in REPORT)
LAM = 5.0       # loading per unit |dP| (calibrated: mean h ~1-3 sustained)
KD = 0.02        # drag load coefficient
CAP = 2.5       # load capacity
LEAK = 0.01  # continuous venting leak per latch
SHARE = 3.0 / 5.0
PERT = 2.5      # reconfiguration perturbation gain
W0 = 0.0015     # base wall loss per latch
W1 = 0.004      # wall loss growth per unit h
RAD = 1.0       # lip radiation conductance (0 = sealed lips)
SUBSTEPS = 3    # stability substeps per latch (area-ratio stiffness)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def area_profile(params, n=N):
    """Geometry parameters -> area function A_i (cm^2), glottis->lips.

    params = [Ap0, Ap1, xc, w, Ac, Ao, Al, liplen]: pharynx taper
    Ap0->Ap1, constriction centre xc / width w / area Ac, oral area
    Ao, lip area Al reached over last liplen sites. (Family enriched
    at seal restatement 2: single-area pharynx could not suppress the
    back-cavity mode for /i/.)
    """
    Ap0, Ap1, xc, w, Ac, Ao, Al, liplen = params
    i = np.arange(n, dtype=float)
    A = Ap0 + (Ap1 - Ap0) * smoothstep(i / max(xc, 1.0))
    A = A + (Ao - A) * smoothstep((i - (xc - w)) / (2 * w + 1e-9))
    dip = np.exp(-0.5 * ((i - xc) / (w * 0.55 + 1e-9)) ** 2)
    A = A * (1 - dip) + Ac * dip
    lip = smoothstep((i - (n - 1 - liplen)) / max(liplen, 1e-9))
    A = A * (1 - lip) + Al * lip
    return np.maximum(A, 0.08)


def transfer_function(A, freqs, rad=RAD, w0=W0):
    """Load-free tract transfer H(f) = Out/S via backward chain propagation.

    Same equations as the time-domain scheme (credit=1): with
    s = 1-z^-1, sp = 1-(1-w0)z^-1:
      Q_i = -Ae_i (P_{i+1}-P_i)/s ;  sp*A_i*P_i = -Q_i + Q_{i-1}
    Propagate (P, Q) from lips (P_{N-1}=1) to glottis; H = Out/Q_-1,
    Out = rad*A_{N-1}*P_{N-1}. Vectorized over frequencies.
    """
    A = np.asarray(A, dtype=float)
    n = len(A)
    Ae = np.sqrt(A[:-1] * A[1:])
    S = SUBSTEPS
    zinv = np.exp(-2j * np.pi * np.asarray(freqs) / (S * FS_I))
    s = S * (1 - zinv)
    sp = S * (1 - (1 - w0 / S) * zinv)
    P = np.ones_like(zinv)                      # P_{N-1} = 1
    Q = rad * A[-1] * P / s                     # Q_lip
    Q = sp * A[-1] * P + Q                      # Q_{N-2}
    for i in range(n - 2, -1, -1):
        P = P + s * Q / Ae[i]                   # P_i
        Q = sp * A[i] * P + Q                   # Q_{i-1}
    out = rad * A[-1] * 1.0
    return out / Q


def measure_formants(A, rad=RAD):
    """Declared procedure: peaks of |H(f)|, F1 in 150-1000, F2 above."""
    freqs = np.linspace(50, 4000, 3951)
    H = transfer_function(A, freqs, rad=rad)
    mag = 20 * np.log10(np.abs(H) + 1e-12)
    peaks, props = find_peaks(mag, prominence=5.0, distance=20)
    pf = freqs[peaks]
    F1 = next((float(f) for f in pf if 150 <= f <= 1000), None)
    F2 = next((float(f) for f in pf if F1 is not None and f >= F1 + 250 and f <= 3500), None)
    F3 = next((float(f) for f in pf if F2 is not None and f >= F2 + 250 and f <= 3900), None)
    return F1, F2, F3, freqs, mag


class Tract:
    def __init__(self, A, load_free=False, vent=True, rad=RAD,
                 lam=LAM, kd=KD, cap=CAP, leak=LEAK, pert=PERT,
                 w0=W0, w1=W1, seed=1234):
        self.A = np.array(A, dtype=float)
        self.n = len(A)
        self.P = np.zeros(self.n)
        self.U = np.zeros(self.n - 1)
        self.Ulip = 0.0
        self.h = np.zeros(self.n)
        self.load_free = load_free
        self.vent = vent
        self.rad = rad
        self.lam, self.kd, self.cap = lam, kd, cap
        self.leak = leak if vent else 0.0
        self.pert = pert
        self.w0, self.w1 = w0, w1
        self.rng = np.random.default_rng(seed)
        self.Qlip_prev = 0.0
        self.vented_total = 0.0
        self.reconfig_count = 0
        self._refresh()

    def _refresh(self):
        self.Ae = np.sqrt(self.A[:-1] * self.A[1:])
        dA = np.abs(np.diff(self.Ae))
        sA = self.Ae[1:] + self.Ae[:-1]
        self.mismatch = np.zeros(self.n - 1)
        self.mismatch[:-1] = dA / (sA + 1e-12)

    def set_areas(self, A):
        self.A = np.array(A, dtype=float)
        self._refresh()

    def step(self, flow):
        P, U, h = self.P, self.U, self.h
        A, Ae = self.A, self.Ae
        S = SUBSTEPS
        dP_acc = np.zeros(self.n)
        flux_acc = np.zeros(self.n - 1)
        out = 0.0
        for _ in range(S):
            he = 0.5 * (h[:-1] + h[1:])
            credit = 1.0 / (1.0 + he)
            U -= credit * (P[1:] - P[:-1]) / S
            Q = Ae * U
            Qlip = self.rad * A[-1] * self.Ulip
            dP = np.empty(self.n)
            dP[0] = -(Q[0] - flow) / A[0] / S
            dP[1:-1] = -(Q[1:] - Q[:-1]) / A[1:-1] / S
            dP[-1] = -(Qlip - Q[-1]) / A[-1] / S
            P += dP
            dP_acc += np.abs(dP)
            flux_acc += np.abs(Q)
            self.Ulip += P[-1] / S
            Qlip_new = self.rad * A[-1] * self.Ulip
            out = Qlip_new - self.Qlip_prev
            self.Qlip_prev = Qlip_new
            loss = self.w0 + (0.0 if self.load_free else self.w1 * h)
            P *= (1.0 - loss / S)
        if not self.load_free:
            h += self.lam * dP_acc
            dl = self.kd * self.mismatch * flux_acc
            h[:-1] += 0.5 * dl
            h[1:] += 0.5 * dl
            if self.rad > 0 and self.vent:
                # radiation carries load out at the lips (vent path)
                # radiated energy carries load out of the whole tract:
                # fractional vent proportional to radiated outflow
                frac = min(self.rad * (0.004 + 40.0 * abs(self.Qlip_prev)), 0.16)
                amt_r = frac * h
                h -= amt_r
                self.vented_total += float(amt_r.sum())
            if self.leak > 0:
                amt = self.leak * h
                h -= amt
                back = SHARE * amt
                h[:-1] += 0.5 * back[1:]
                h[1:] += 0.5 * back[:-1]
                self.vented_total += float(amt.sum())
            over = h > self.cap
            if np.any(over):
                amt = np.where(over, (h - self.cap / 2) * 0.5, 0.0)
                h -= amt
                noise = self.rng.random(self.n) * 2 - 1
                P += self.pert * np.minimum(amt, 0.35) * noise * (0.02 + np.abs(P)) / (1.0 + np.abs(P) / 0.5) * 1.0  # injection bounded; vent rate unbounded
                self.vented_total += float(amt.sum())
                self.reconfig_count += int(over.sum())
        return out


class GlottalSource:
    """LF-style flow pulses; source load sags F0, grows jitter."""

    def __init__(self, f0=120.0, amp=1.0, load=True, seed=99):
        self.f0 = f0
        self.amp = amp
        self.load = load
        self.hs = 0.0
        self.phase = 0.0
        self.T = FS_I / f0
        self.prev = 0.0
        self.rng = np.random.default_rng(seed)
        self.f0_track = []

    def set_f0(self, f0):
        self.f0 = f0

    def step(self):
        # period with sag + jitter from source load
        hs_n = min(self.hs, 2.0) / 2.0
        sag = 1.0 + (0.15 * hs_n if self.load else 0.0)
        jit = (0.001 + 0.005 * hs_n) if self.load else 0.0
        T = FS_I / self.f0 * sag
        self.phase += 1.0 / (T * (1.0 + jit * self.rng.standard_normal()))
        if self.phase >= 1.0:
            self.phase -= 1.0
            self.f0_track.append(self.f0 / sag)
        ph = self.phase
        # LF-style: opening sin^2 to 0.65, sharp closure to 0.8, closed rest
        if ph < 0.65:
            flow = np.sin(np.pi * ph / 0.65 * 0.5) ** 2
        elif ph < 0.8:
            flow = np.cos(np.pi * (ph - 0.65) / 0.15 * 0.5) ** 2
        else:
            flow = 0.0
        flow *= self.amp
        if self.load:
            self.hs += 0.002 * abs(flow - self.prev) * 50
            self.hs *= (1 - 0.00005)  # source venting (recovery)
        self.prev = flow
        return flow


def render(A_or_fn, secs, f0=120.0, amp=1.0, load_free=False, vent=True,
           rad=RAD, source="voice", f0_fn=None, seed=1234, tract_kw=None):
    """Render audio. A_or_fn: area array or callable(t)->areas (called per 5ms).
    Returns (audio_44100 float array, tract, source_obj)."""
    nsteps = int(secs * FS_I)
    A0 = A_or_fn(0.0) if callable(A_or_fn) else A_or_fn
    tract = Tract(A0, load_free=load_free, vent=vent, rad=rad, seed=seed,
                  **(tract_kw or {}))
    src = GlottalSource(f0=f0, amp=amp, load=not load_free)
    rng = np.random.default_rng(seed + 7)
    out = np.zeros(nsteps)
    block = int(FS_I * 0.005)
    for k in range(nsteps):
        if callable(A_or_fn) and k % block == 0:
            tract.set_areas(A_or_fn(k / FS_I))
        if f0_fn is not None and k % block == 0:
            src.set_f0(f0_fn(k / FS_I))
        if source == "voice":
            flow = src.step()
        elif source == "noise":
            flow = amp * (rng.random() * 2 - 1)
        else:
            flow = 0.0
        out[k] = tract.step(flow)
    audio = resample_poly(out, 441, 880)
    return audio, tract, src


def write_wav(path, audio, target_dbfs=-15.0):
    """RMS-normalize to target, 10ms fades, 16-bit PCM 44.1kHz."""
    import wave, struct
    x = np.array(audio, dtype=float)
    rms = np.sqrt(np.mean(x ** 2)) + 1e-12
    g = 10 ** (target_dbfs / 20) / rms
    x = x * g
    peak = np.max(np.abs(x))
    if peak > 0.98:
        x *= 0.98 / peak
    fade = int(FS_OUT * 0.01)
    x[:fade] *= np.linspace(0, 1, fade)
    x[-fade:] *= np.linspace(1, 0, fade)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(FS_OUT)
        w.writeframes(pcm.tobytes())
    return float(np.sqrt(np.mean(x ** 2))), float(np.max(np.abs(x)))
