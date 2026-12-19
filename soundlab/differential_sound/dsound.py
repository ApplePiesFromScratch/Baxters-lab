"""Differential Sound: sound as differential propagation.

Medium sites carry readings (v, r) and loaded history h.
Propagation credit on an edge: c0 * G_edge / (1 + h_edge).
Rate component carries propagation: r += sum credit*(v_nb - v); v += r.
Loading: h += lam * |r| (rate events are the interactions).
Drag: edge mismatch (|dG| + |dh|/10) manufactures load kd*mismatch*|flux|.
Venting: h > cap vents toward cap/2 at bounded rate; 3/5 returns as
neighbour load (perturbation share, stipulated).
All rules derived in SEAL.md from USEFUL_PATTERN.md. No imported rules:
classical acoustics appears only as labelled comparison readings.
"""
import numpy as np

C0 = 0.20          # base coupling (latch stability priced in report)
LAM = 0.02         # loading rate per unit |r|
KD = 0.05          # drag load coefficient
CAP = 6.0          # load capacity
SHARE = 3.0 / 5.0  # perturbation return share


class Medium1D:
    def __init__(self, n, G=None, lam=LAM, kd=KD, cap=CAP, vent=0.0,
                 load_free=False, rate_weight=True, drag=True, leak=0.0):
        self.n = n
        self.v = np.zeros(n)
        self.r = np.zeros(n)
        self.h = np.zeros(n)
        self.G = np.ones(n) if G is None else np.array(G, dtype=float)
        self.lam = lam
        self.kd = kd
        self.cap = cap
        self.vent = vent
        self.load_free = load_free
        self.rate_weight = rate_weight
        self.drag = drag
        self.leak = leak
        self.vented_total = 0.0
        self.drag_load_total = 0.0

    def edge_credit(self):
        Ge = np.sqrt(self.G[:-1] * self.G[1:])
        he = 0.5 * (self.h[:-1] + self.h[1:])
        return C0 * Ge / (1.0 + he)

    def step(self, drive=None, damp_ends=0):
        c = self.edge_credit()
        dv = self.v[1:] - self.v[:-1]
        flux = c * dv
        self.r[:-1] += flux
        self.r[1:] -= flux
        self.v += self.r
        if drive is not None:
            self.v[0] = drive
            self.r[0] = 0.0
        if damp_ends > 0:
            # absorbing layer at the RIGHT end only (drive end stays live)
            k = damp_ends
            w = np.linspace(1.0, 0.90, k)
            self.v[-k:] *= w; self.r[-k:] *= w
        if not self.load_free:
            w = np.abs(self.r) if self.rate_weight else np.abs(self.v)
            self.h += self.lam * w
            if self.drag:
                mismatch = np.abs(np.diff(self.G)) + np.abs(np.diff(self.h)) / 10.0
                dl = self.kd * mismatch * np.abs(flux)
                self.h[:-1] += 0.5 * dl
                self.h[1:] += 0.5 * dl
                self.drag_load_total += float(dl.sum())
            if self.leak > 0:
                # continuous simplicity venting: leak*h returns to field,
                # SHARE of it re-enters neighbours as perturbation load
                amt = self.leak * self.h
                self.h -= amt
                back = SHARE * amt
                self.h[:-1] += 0.5 * back[1:]
                self.h[1:] += 0.5 * back[:-1]
                self.vented_total += float(amt.sum())
            if self.vent > 0:
                over = self.h > self.cap
                if np.any(over):
                    amt = np.minimum(self.vent, self.h - 0.5 * self.cap)
                    amt = np.where(over, amt, 0.0)
                    self.h -= amt
                    self.vented_total += float(amt.sum())
                    back = SHARE * amt
                    self.h[:-1] += 0.5 * back[1:]
                    self.h[1:] += 0.5 * back[:-1]


def packet_signal(t, lam_cells, cycles=6, amp=1.0):
    """Gaussian-modulated sinusoid, wavelength lam_cells (latch units)."""
    omega = 2 * np.pi / lam_cells * 0.42  # approx phase advance per latch at c~0.42
    dur = cycles * lam_cells / 0.42
    sig = np.zeros_like(t, dtype=float)
    tc = dur / 2
    sig = amp * np.exp(-((t - tc) ** 2) / (2 * (dur / 5) ** 2)) * np.sin(omega * (t - tc))
    return sig, tc


def s1_speed(lam_cells, load_free=False, rate_weight=True, shuffle=False,
             n=500, probe=340, tmax=1600, lam=LAM, seed=7):
    rng = np.random.default_rng(seed)
    G = np.ones(n)
    if shuffle:
        G = rng.permutation(np.linspace(0.6, 1.4, n))
    m = Medium1D(n, G=G, lam=lam, load_free=load_free, rate_weight=rate_weight)
    t = np.arange(tmax, dtype=float)
    sig, tc = packet_signal(t, lam_cells)
    series = np.zeros(tmax)
    for i in range(tmax):
        m.step(drive=sig[i], damp_ends=30)
        series[i] = m.v[probe]
    e = series ** 2
    if e.sum() <= 0:
        return float('nan'), series, m
    t_arr = float((t * e).sum() / e.sum())
    return probe / (t_arr - tc), series, m


class Medium2D:
    def __init__(self, n, lam=LAM, kd=KD, cap=CAP, vent=0.0, load_free=False, leak=0.0):
        self.n = n
        self.v = np.zeros((n, n)); self.r = np.zeros((n, n)); self.h = np.zeros((n, n))
        self.G = np.ones((n, n))
        self.lam = lam; self.kd = kd; self.cap = cap; self.vent = vent; self.leak = leak
        self.load_free = load_free
        self.vented_total = 0.0

    def step(self, drive_val=0.0):
        he_x = 0.5 * (self.h[:, :-1] + self.h[:, 1:])
        cx = C0 * 0.5 / (1.0 + he_x)
        fx = cx * (self.v[:, 1:] - self.v[:, :-1])
        he_y = 0.5 * (self.h[:-1, :] + self.h[1:, :])
        cy = C0 * 0.5 / (1.0 + he_y)
        fy = cy * (self.v[1:, :] - self.v[:-1, :])
        self.r[:, :-1] += fx; self.r[:, 1:] -= fx
        self.r[:-1, :] += fy; self.r[1:, :] -= fy
        self.v += self.r
        # radiation venting: absorbing boundary layer (outer 4 cells)
        w = np.linspace(0.90, 1.0, 4)
        self.v[:4, :] *= w[:, None]; self.r[:4, :] *= w[:, None]
        self.v[-4:, :] *= w[::-1][:, None]; self.r[-4:, :] *= w[::-1][:, None]
        self.v[:, :4] *= w[None, :]; self.r[:, :4] *= w[None, :]
        self.v[:, -4:] *= w[::-1][None, :]; self.r[:, -4:] *= w[::-1][None, :]
        c = self.n // 2
        self.v[c, c] += drive_val
        if not self.load_free:
            self.h += self.lam * np.abs(self.r)
            mmx = np.abs(np.diff(self.h, axis=1)) / 10.0
            dlx = self.kd * mmx * np.abs(fx)
            self.h[:, :-1] += 0.5 * dlx; self.h[:, 1:] += 0.5 * dlx
            mmy = np.abs(np.diff(self.h, axis=0)) / 10.0
            dly = self.kd * mmy * np.abs(fy)
            self.h[:-1, :] += 0.5 * dly; self.h[1:, :] += 0.5 * dly
            if self.leak > 0:
                amt = self.leak * self.h
                self.h -= amt
                back = SHARE * amt
                self.h[:, :-1] += 0.25 * back[:, 1:]; self.h[:, 1:] += 0.25 * back[:, :-1]
                self.h[:-1, :] += 0.25 * back[1:, :]; self.h[1:, :] += 0.25 * back[:-1, :]
                self.vented_total += float(amt.sum())
            if self.vent > 0:
                over = self.h > self.cap
                amt = np.where(over, np.minimum(self.vent, self.h - 0.5 * self.cap), 0.0)
                self.h -= amt
                self.vented_total += float(amt.sum())
                back = SHARE * amt
                self.h[:, :-1] += 0.25 * back[:, 1:]; self.h[:, 1:] += 0.25 * back[:, :-1]
                self.h[:-1, :] += 0.25 * back[1:, :]; self.h[1:, :] += 0.25 * back[:-1, :]

    def ring_flux(self, r_in=6, r_out=9):
        """Outward power-like flux across the ring boundary (named proxy)."""
        n = self.n; c = n // 2
        yy, xx = np.mgrid[0:n, 0:n]
        rad = np.sqrt((xx - c) ** 2 + (yy - c) ** 2)
        band = (rad >= r_in) & (rad < r_out)
        # flux proxy: sum over band edges of credit*(v_in - v_out)*r_in
        he = 0.5 * (self.h[:, :-1] + self.h[:, 1:])
        cx = C0 * 0.5 / (1.0 + he)
        fx = cx * (self.v[:, :-1] - self.v[:, 1:]) * self.r[:, :-1]
        he2 = 0.5 * (self.h[:-1, :] + self.h[1:, :])
        cy = C0 * 0.5 / (1.0 + he2)
        fy = cy * (self.v[:-1, :] - self.v[1:, :]) * self.r[:-1, :]
        return float(fx[band[:, :-1]].sum() + fy[band[:-1, :]].sum())
