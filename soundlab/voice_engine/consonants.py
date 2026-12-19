"""Consonants + context/history/feedback for Baxter Voice Engine.

Mechanisms (SEAL2.md):
- Turbulence source: propagation the harmonic alphabet cannot
  designate, generated at a constriction site; jet velocity sets
  spectral tilt, front-cavity geometry shapes resonances.
- Closure: area -> ~0; pressure and load accumulate behind it;
  release vents stored pressure as a burst.
- Nasal branch: coupled side chain at the velum; oral side cavity
  prints anti-formants by its length.
- Source-tract feedback: glottal flow scales with transglottal
  pressure (Psub - P0s).
- Coarticulation: areas lag toward targets (first-order); the load
  field h persists across segments. State is never reset at
  phoneme boundaries.
"""
import numpy as np
from scipy.signal import resample_poly
from engine import (N, FS_I, FS_OUT, Tract, GlottalSource, area_profile,
                    transfer_function, RAD, SUBSTEPS)

# ---------- geometry helpers ----------
def constrict(A, site, area, width=1.2):
    A = np.array(A, dtype=float)
    i = np.arange(len(A), dtype=float)
    dip = np.exp(-0.5 * ((i - site) / width) ** 2)
    A = A * (1 - dip) + area * dip
    return np.maximum(A, 0.01)

def closure_area(A, site):
    """Full closure: area -> 0.002 at site, dip width 1.6 (two
    adjacent edges near-zero: flow blocked, pressure stores)."""
    return constrict(A, site, 0.002, width=1.6)

def front_channel(A, site, area=2.2):
    """Narrow the cavity ahead of a fricative constriction (tongue
    groove / teeth channel): front-cavity resonances sharpen."""
    A = np.array(A, dtype=float)
    A[site + 1:] = np.minimum(A[site + 1:], area)
    return A

def lip_round(A, lip_area=0.8, n_sites=3):
    A = np.array(A, dtype=float)
    for k in range(n_sites):
        idx = len(A) - 1 - k
        w = 1.0 - k / n_sites
        A[idx] = A[idx] * (1 - w) + lip_area * w
    return A

SITES = {"s": 41, "sh": 36, "f": 43, "t": 41, "k": 33, "p": 43, "n": 41, "m": 43}

# ---------- tract with nasal branch + turbulence ----------
class CTract(Tract):
    SUB = 12
    RE_K = 4e-5  # vowel edges ~undamped; closure edges hit the cap
    def __init__(self, A, nasal_M=22, velum_site=30, **kw):
        super().__init__(A, **kw)
        self.M = nasal_M
        self.velum_site = velum_site
        self.An = np.linspace(3.0, 1.4, nasal_M)
        self.Aen = np.sqrt(self.An[:-1] * self.An[1:])
        self.Pn = np.zeros(nasal_M)
        self.Un = np.zeros(nasal_M - 1)
        self.Unose = 0.0
        self.Qnose_prev = 0.0
        self.gv = 0.0            # velum conductance (0 = closed)
        self.rad_n = 1.0
        self.w_nasal = 0.010     # nasal walls are lossy (declared)
        self.turb_lp = 0.0
        self.turb_lp2 = 0.0
        self.breath_lp = 0.0

    def step(self, flow, turb=None, breath_gain=0.0):
        """turb = (site, gain, fc) or None. breath_gain: glottal
        turbulence gain (propagation undesignated in vowel alphabet)."""
        P, U, h = self.P, self.U, self.h
        A, Ae = self.A, self.Ae
        S = self.SUB  # closure stiffness needs more substeps (dev cases 2026-12-17)
        dP_acc = np.zeros(self.n)
        flux_acc = np.zeros(self.n - 1)
        out_acc = 0.0
        v = self.velum_site
        for _ in range(S):
            he = 0.5 * (h[:-1] + h[1:])
            credit = 1.0 / (1.0 + he)
            # viscous edge resistance (Poiseuille mechanism): narrow
            # channels resist flow ~1/A^2; closures block, fricative
            # constrictions damp mildly. Declared in SEAL2 restatement.
            Re = np.minimum(self.RE_K * (3.0 / Ae) ** 2, 5.0)
            U *= (1.0 - Re / S)
            U -= credit * (P[1:] - P[:-1]) / S
            Q = Ae * U
            Qlip = self.rad * A[-1] * self.Ulip
            # nasal branch
            Qv = self.gv * (P[v] - self.Pn[0])
            self.Un -= (self.Pn[1:] - self.Pn[:-1]) / S
            Qn = self.Aen * self.Un
            Qnose = self.rad_n * self.An[-1] * self.Unose
            dPn = np.empty(self.M)
            dPn[0] = -(Qn[0] - Qv) / self.An[0] / S
            dPn[1:-1] = -(Qn[1:] - Qn[:-1]) / self.An[1:-1] / S
            dPn[-1] = -(Qnose - Qn[-1]) / self.An[-1] / S
            self.Pn += dPn
            self.Unose += self.Pn[-1] / S
            Qnose_new = self.rad_n * self.An[-1] * self.Unose
            out_acc += Qnose_new - self.Qnose_prev
            self.Qnose_prev = Qnose_new
            self.Pn *= (1.0 - self.w_nasal / S)
            # oral pressures
            dP = np.empty(self.n)
            dP[0] = -(Q[0] - flow) / A[0] / S
            dP[1:-1] = -(Q[1:] - Q[:-1]) / A[1:-1] / S
            dP[-1] = -(Qlip - Q[-1]) / A[-1] / S
            dP[v] -= Qv / A[v] / S
            P += dP
            dP_acc += np.abs(dP)
            flux_acc += np.abs(Q)
            self.Ulip += P[-1] / S
            Qlip_new = self.rad * A[-1] * self.Ulip
            out_acc += Qlip_new - self.Qlip_prev
            self.Qlip_prev = Qlip_new
            loss = self.w0 + (0.0 if self.load_free else self.w1 * h)
            P *= (1.0 - loss / S)
            # turbulence injection at constriction site
            if turb is not None:
                site, gain, fc = turb
                alpha = 1.0 - np.exp(-2 * np.pi * fc / (S * FS_I))
                white = self.rng.standard_normal()
                self.turb_lp += alpha * (white - self.turb_lp)
                self.turb_lp2 += alpha * (self.turb_lp - self.turb_lp2)
                P[site] += gain * self.turb_lp2 / S
            if breath_gain > 0:
                alpha = 1.0 - np.exp(-2 * np.pi * 3500.0 / (S * FS_I))
                white = self.rng.standard_normal()
                self.breath_lp += alpha * (white - self.breath_lp)
                P[1] += breath_gain * self.breath_lp / S
        if not self.load_free:
            # load accrues at a bounded rate per latch (history is
            # built by interactions, not injected unboundedly)
            dh = np.minimum(self.lam * dP_acc, 0.5)
            h += dh
            dl = np.minimum(self.kd * self.mismatch * flux_acc, 0.5)
            h[:-1] += 0.5 * dl
            h[1:] += 0.5 * dl
            if self.rad > 0 and self.vent:
                frac = min(self.rad * (0.004 + 40.0 * abs(self.Qlip_prev)), 0.16)
                amt_r = frac * h
                h -= amt_r
                self.vented_total += float(amt_r.sum())
            if self.leak > 0:
                amt = self.leak * h
                h -= amt
                back = (3.0 / 5.0) * amt
                h[:-1] += 0.5 * back[1:]
                h[1:] += 0.5 * back[:-1]
                self.vented_total += float(amt.sum())
            over = h > self.cap
            if np.any(over):
                amt = np.where(over, (h - self.cap / 2) * 0.5, 0.0)
                h -= amt
                noise = self.rng.random(self.n) * 2 - 1
                P += self.pert * np.minimum(amt, 0.35) * noise * (0.02 + np.abs(P)) / (1.0 + np.abs(P) / 0.5)
                self.vented_total += float(amt.sum())
                self.reconfig_count += int(over.sum())
        return out_acc

# ---------- feedback source ----------
class FSource(GlottalSource):
    """Glottal source with source-tract feedback: flow scales with
    transglottal pressure (Psub - P0s). Psub = 0.35 model units:
    lungs supply pressure, not infinite flow (dev case: uncapped
    DC flow drove closure pressure to 16). DC/aspiration flow is
    likewise pressure-limited: flow = G*(Psub - P0f)."""
    PSUB = 0.35
    def step(self, P0s=0.0, feedback=True):
        flow = super().step()
        if feedback:
            factor = float(np.clip((self.PSUB - P0s) / (self.PSUB - 0.05), 0.0, 1.2) ** 1.5)
        else:
            factor = 1.0
        return flow * factor, factor

# ---------- turbulence parameters from jet mechanism ----------
def turb_params(A_constriction, flow_dc):
    """Jet velocity sets tilt (Strouhal-style): narrower constriction
    and stronger flow -> faster jet -> higher cutoff and gain."""
    jet = flow_dc / max(A_constriction, 0.02)
    fc = float(np.clip(1400.0 * (jet ** 0.55), 700.0, 15000.0))
    gain = float(0.55 * flow_dc * (jet ** 0.25))
    return gain, fc

# ---------- sequence renderer ----------
def render_seq(segments, feedback=True, tau_default=0.040, seed=1234,
               load_free=False, breath=True, f0=120.0, record_input=False):
    """segments: list of dicts:
      dur, target (area array), source ('voice'|'dc'|'silent'),
      turb (None|'constriction'|'glottal'), constriction (site, area),
      velum (0/1), tau (s), release_site (int|None), dc_flow (float)
    Returns (audio44, info). Tract state persists across segments."""
    total = sum(s["dur"] for s in segments)
    nsteps = int(total * FS_I)
    A_state = np.array(segments[0]["target"], dtype=float)
    tract = CTract(A_state, load_free=load_free, seed=seed)
    src = FSource(f0=f0, load=not load_free)
    rng = np.random.default_rng(seed + 11)
    out = np.zeros(nsteps)
    inp = np.zeros(nsteps) if record_input else None
    P0s = 0.0
    P0f = 0.0
    gv_state = 0.0
    prev_flow = 0.0
    info = {"P0s": [], "Pback": [], "P0ac": [], "F2geo": [], "times": [], "vot": {}, "h_mean": []}
    # segment boundaries in latches
    bounds = []
    acc = 0
    for s in segments:
        n = int(s["dur"] * FS_I)
        bounds.append((acc, acc + n, s))
        acc += n
    block = int(FS_I * 0.005)
    seg_idx = 0
    p0_buf = []
    voicing_on = True
    release_t = None
    p0f_peak = 1e-6
    for k in range(nsteps):
        while seg_idx < len(bounds) - 1 and k >= bounds[seg_idx][1]:
            seg_idx += 1
            s_new = bounds[seg_idx][2]
            if s_new.get("release_site") is not None:
                voicing_on = False
                release_t = k / FS_I
                p0f_peak = max(P0f, 1e-6)
                info["vot"]["p0f_peak"] = float(p0f_peak)
                info["vot"]["release_t"] = release_t
                info["vot"]["release_site"] = s_new["release_site"]
        s = bounds[seg_idx][2]
        tau = s.get("tau", tau_default)
        alpha = 1.0 - np.exp(-1.0 / (FS_I * max(tau, 1e-4)))
        A_state = A_state + (np.array(s["target"], dtype=float) - A_state) * alpha
        p0_buf.append(float(tract.P[0]))
        if k % block == 0:
            info["P0ac"].append(float(np.std(p0_buf)) if len(p0_buf) > 2 else 0.0)
            p0_buf = []
            tract.set_areas(A_state)
            # geometry F2 reading (declared procedure for C4)
            try:
                from engine import measure_formants
                F1, F2, F3, *_ = measure_formants(A_state)
            except Exception:
                F2 = None
            info["F2geo"].append(F2)
            info["times"].append(k / FS_I)
            info["h_mean"].append(float(np.mean(tract.h)))
            info["Pback"].append(float(np.mean(tract.P[36:43])))
        gv_tgt = s.get("gv", 0.8) if s.get("velum", 0) else 0.0
        gv_state += (gv_tgt - gv_state) * (1.0 - np.exp(-1.0 / (FS_I * 0.030)))
        tract.gv = gv_state
        # voicing restart condition after release
        if not voicing_on and release_t is not None:
            site = s["release_site"]
            if P0f < 0.7 * p0f_peak and A_state[site] > 0.35 * float(s['target'][site]):
                voicing_on = True
                info["vot"]["vot_ms"] = (k / FS_I - release_t) * 1000.0
        mode = s.get("source", "voice")
        if mode == "voice" and not voicing_on:
            mode = "asp"
        if mode == "voice":
            flow, factor = src.step(P0s=P0s, feedback=feedback)
        elif mode in ("dc", "asp"):
            # pressure-limited lung supply: flow stops as oral
            # pressure approaches subglottal pressure
            flow = float(np.clip(2.0 * (FSource.PSUB - P0f), 0.0, 1.2))
        elif mode == "noise":
            flow = rng.standard_normal() * 0.8
        else:
            flow = 0.0
        if inp is not None:
            inp[k] = flow
        turb = None
        if s.get("turb") == "constriction" and s.get("constriction"):
            site, ac = s["constriction"]
            gain, fc = turb_params(ac, s.get("dc_flow", 0.9))
            turb = (site, gain, fc)
        elif s.get("turb") == "glottal" or mode == "asp":
            turb = (1, 0.35, 3000.0)
        breath_gain = 0.0
        if breath and mode == "voice":
            breath_gain = float(np.clip(abs(flow - prev_flow) * 2.2, 0.0, 0.10))
        prev_flow = flow
        out[k] = tract.step(flow, turb=turb, breath_gain=breath_gain)
        P0s += 0.001 * (tract.P[0] - P0s)
        P0f += 0.01 * (tract.P[0] - P0f)
        if k % block == 0:
            info["P0s"].append(P0s)
    audio = resample_poly(out, 441, 880)
    if inp is not None:
        info["input"] = resample_poly(inp, 441, 880)
    info["tract"] = tract
    return audio, info
