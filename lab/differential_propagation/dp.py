"""Differential Propagation instrument.

Built from James's Useful Pattern (framework/USEFUL_PATTERN.md).
Every update rule is derived in SEAL.md from the pattern text:
  R1 propagate: credit rate = G(target)/(1+h(source))
  R2 load: propagation adds delta_load; drive adds load_rate
  R3 drag: demand d = h; mismatch slows propagation, loads interface
  R4 reconfigure/vent: h > cap -> vent toward cap/2 at vent_rate
  R5 perturb: vented simplicity loads neighbours (perturb_frac share)

Exact route: Fractions. Float route: same code, float parameters.
No imported rules: no diffusion equation, no borrowed CA rules.
"""
from fractions import Fraction
import random

F = Fraction

PARAMS = dict(
    delta_load=F(1, 10),      # R2: history gained per propagation event
    drag_coef=F(1, 2),        # R3: propagation slowdown per unit mismatch
    drag_load=F(1, 20),       # R3: interface load per unit mismatch per latch
    perturb_frac=F(3, 5),     # R5: share of vented load arriving as perturbation
    cap=F(8),                 # R4: capacity on flat field (load units)
)


def num(x, exact):
    return F(x) if exact else float(x)


def neighbours(x, y, nx, ny):
    out = []
    if x > 0:
        out.append((x - 1, y))
    if x < nx - 1:
        out.append((x + 1, y))
    if y > 0:
        out.append((x, y - 1))
    if y < ny - 1:
        out.append((x, y + 1))
    return out


# ---------------------------------------------------------------- B1
def b1_front(h0, T=60, n=81, exact=True, delta_load=None, G=None):
    """Seed center pattern with loaded history h0 on flat field G=1.
    Returns (radius after T latches, radius history)."""
    if delta_load is None:
        delta_load = PARAMS["delta_load"]
    dl = num(delta_load, exact)
    one = num(1, exact)
    zero = num(0, exact)
    g = num(1, exact) if G is None else G
    c = n // 2
    occ = [[False] * n for _ in range(n)]
    h = [[zero] * n for _ in range(n)]
    credit = [[zero] * n for _ in range(n)]
    occ[c][c] = True
    h[c][c] = num(h0, exact)
    radii = []
    for _ in range(T):
        new = []
        for y in range(n):
            for x in range(n):
                if occ[y][x]:
                    continue
                best_rate = None
                best_h = None
                for (nx_, ny_) in neighbours(x, y, n, n):
                    if occ[ny_][nx_]:
                        gv = g[y][x] if isinstance(g, list) else g
                        rate = gv / (one + h[ny_][nx_])
                        if best_rate is None or rate > best_rate:
                            best_rate = rate
                            best_h = h[ny_][nx_]
                if best_rate is not None:
                    credit[y][x] += best_rate
                    if credit[y][x] >= one:
                        new.append((x, y, best_h + dl))
        for (x, y, hv) in new:
            occ[y][x] = True
            h[y][x] = hv
        r = 0
        for y in range(n):
            for x in range(n):
                if occ[y][x]:
                    d = abs(x - c) + abs(y - c)
                    if d > r:
                        r = d
        radii.append(r)
    return radii[-1], radii


def b1(exact=True):
    out = {}
    for h0 in (0, 2, 5, 10):
        r, hist = b1_front(h0, exact=exact)
        out[h0] = dict(radius=r, speed=F(r, 60) if exact else r / 60, hist=hist)
    return out


# ---------------------------------------------------------------- B2
def b2_cross(mismatch, exact=True):
    """A (h=2) advances 10 columns into B territory (demand mismatch m).
    Loading frozen in this cut. Returns (latches, interface drag-load gain)."""
    nx, ny = 61, 21
    one = num(1, exact)
    zero = num(0, exact)
    hA = num(2, exact)
    m = num(mismatch, exact)
    rate = one / ((one + hA) * (one + PARAMS["drag_coef"] * m)) if exact else \
        1.0 / (3.0 * (1.0 + 0.5 * float(mismatch)))
    isA = [[x < 20 for x in range(nx)] for _ in range(ny)]
    credit = [[zero] * nx for _ in range(ny)]
    drag_gain = zero
    latches = 0
    while True:
        latches += 1
        new = []
        for y in range(ny):
            for x in range(20, nx):
                if isA[y][x]:
                    continue
                adjA = any(isA[ny_][nx_] for (nx_, ny_) in neighbours(x, y, nx, ny))
                if adjA:
                    credit[y][x] += rate
                    if credit[y][x] >= one:
                        new.append((x, y))
        # interface drag load: B sites adjacent to A gain mismatch/20
        gain_this = zero
        for y in range(ny):
            for x in range(20, nx):
                if not isA[y][x] and any(isA[ny_][nx_] for (nx_, ny_) in neighbours(x, y, nx, ny)):
                    gain_this = m * num(PARAMS["drag_load"], exact)
                    break
            if gain_this:
                break
        drag_gain += gain_this
        for (x, y) in new:
            isA[y][x] = True
        if any(isA[y][30] for y in range(ny)):
            break
        if latches > 10000:
            raise RuntimeError("B2 did not cross")
    return latches, drag_gain


def b2(exact=True):
    out = {}
    for m in (0, 1, 2, 4, 8):
        t, g = b2_cross(m, exact=exact)
        out[m] = dict(latches=t, drag_gain=g)
    base = out[0]["latches"]
    for m in out:
        out[m]["slowdown"] = F(out[m]["latches"], base) if exact else out[m]["latches"] / base
    return out


# ---------------------------------------------------------------- field sim (B3/B4/plants)
class Field:
    def __init__(self, n=41, exact=False, cap_mode="flat", seed=12345):
        self.n = n
        self.exact = exact
        self.rng = random.Random(seed)
        self.cap_mode = cap_mode
        self.cap_flat = num(PARAMS["cap"], exact)
        self.cap = [[self.cap_flat] * n for _ in range(n)]
        if cap_mode in ("static_shuffle", "incoherent"):
            vals = [num(v, exact) for v in range(4, 13)]
            multiset = [vals[i % len(vals)] for i in range(n * n)]
            self.rng.shuffle(multiset)
            self._cap_multiset = multiset
            self._apply_caps(multiset)
        self.h = [[num(0, exact)] * n for _ in range(n)]

    def _apply_caps(self, multiset):
        n = self.n
        for i, v in enumerate(multiset):
            self.cap[i // n][i % n] = v

    def reshuffle_caps(self):
        self.rng.shuffle(self._cap_multiset)
        self._apply_caps(self._cap_multiset)

    def step(self, vent_rate, drive, drive_mask=None, vent_enabled=True,
             frozen=False):
        """One latch: drive (R2), drag load (R3), vent+perturb (R4/R5).
        Returns (reconfig set, total vented, outward perturbation flux info)."""
        n = self.n
        exact = self.exact
        zero = num(0, exact)
        if frozen:
            return set(), zero, {}
        h = self.h
        # R2 drive
        for y in range(n):
            for x in range(n):
                if drive_mask is None or drive_mask[y][x]:
                    h[y][x] += drive
        # R3 drag load: mean neighbour demand mismatch / 20
        dl = num(PARAMS["drag_load"], exact)
        add = [[zero] * n for _ in range(n)]
        drag_total = zero
        for y in range(n):
            for x in range(n):
                nb = neighbours(x, y, n, n)
                s = zero
                for (nx_, ny_) in nb:
                    s += abs(h[y][x] - h[ny_][nx_])
                a = dl * s / num(len(nb), exact)
                add[y][x] = a
                drag_total += a
        for y in range(n):
            for x in range(n):
                h[y][x] += add[y][x]
        # R4/R5 vent + perturb (synchronous from snapshot)
        vented = [[zero] * n for _ in range(n)]
        reconfig = set()
        if vent_enabled:
            for y in range(n):
                for x in range(n):
                    cap = self.cap[y][x]
                    if h[y][x] > cap:
                        v = vent_rate if vent_rate < h[y][x] - cap / 2 else h[y][x] - cap / 2
                        vented[y][x] = v
                        reconfig.add((x, y))
            pf = num(PARAMS["perturb_frac"], exact)
            pert = [[zero] * n for _ in range(n)]
            for (x, y) in sorted(reconfig):  # sorted: float summation order must be deterministic
                nb = neighbours(x, y, n, n)
                share = pf * vented[y][x] / num(len(nb), exact)
                for (nx_, ny_) in nb:
                    pert[ny_][nx_] += share
            for y in range(n):
                for x in range(n):
                    h[y][x] += pert[y][x] - vented[y][x]
        total_vented = sum((vented[y][x] for y in range(n) for x in range(n)), zero)
        return reconfig, total_vented, dict(drag_total=drag_total, vented_grid=vented)

    def mean_h(self):
        n = self.n
        s = sum((self.h[y][x] for y in range(n) for x in range(n)), num(0, self.exact))
        return s / num(n * n, self.exact)

    def max_h(self):
        return max(self.h[y][x] for y in range(self.n) for x in range(self.n))


def episodes(reconfig_history, mean_history, cap, max_history=None):
    """Cascade episodes per restated seal: consecutive nonempty latches,
    >=10 distinct sites, peak site load during episode > 2*cap
    (boundary exceedance). Mean-load growth reported as second reading."""
    out = []
    i = 0
    T = len(reconfig_history)
    while i < T:
        if not reconfig_history[i]:
            i += 1
            continue
        j = i
        sites = set()
        peak = None
        while j < T and reconfig_history[j]:
            sites |= reconfig_history[j]
            if max_history is not None:
                peak = max_history[j] if peak is None else max(peak, max_history[j])
            j += 1
        start_mean = mean_history[i - 1] if i > 0 else mean_history[0]
        end_mean = mean_history[j - 1]
        growth = end_mean - start_mean
        out.append(dict(start=i, end=j - 1, size=len(sites), growth=growth, peak=peak,
                        cascade=(len(sites) >= 10 and peak is not None and peak > 2 * cap)))
        i = j
    return out


def b3_run(vent_rate, n=41, T=300, exact=False, cap_mode="flat",
           vent_enabled=True, frozen=False, drive=None):
    f = Field(n=n, exact=exact, cap_mode=cap_mode)
    # h0 desync variation + center seed (seal)
    for y in range(n):
        for x in range(n):
            f.h[y][x] = num(F(11, 2) + F((31 * x + 17 * y) % 7, 10), exact)
    c = n // 2
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            f.h[c + dy][c + dx] = num(F(15, 2), exact)
    if drive is None:
        drive = num(F(1, 5), exact)
    vr = num(vent_rate, exact)
    rec_hist, mean_hist, max_hist = [], [], []
    hmax = num(0, exact)
    drag_total = num(0, exact)
    for t in range(T):
        if cap_mode == "incoherent":
            f.reshuffle_caps()
        rec, tv, info = f.step(vr, drive, vent_enabled=vent_enabled, frozen=frozen)
        rec_hist.append(rec)
        mean_hist.append(f.mean_h())
        mh = f.max_h()
        max_hist.append(mh)
        drag_total += info.get("drag_total", num(0, exact))
        if mh > hmax:
            hmax = mh
    eps = episodes(rec_hist, mean_hist, num(PARAMS["cap"], exact), max_history=max_hist)
    cascades = [e for e in eps if e["cascade"]]
    return dict(vent=vent_rate, cascades=cascades, n_cascades=len(cascades),
                episodes=eps, h_max=hmax, mean_hist=mean_hist,
                rec_hist=rec_hist, drag_total=drag_total, field=f)


def b3_sweep(exact=False, n=41, T=300, cap_mode="flat"):
    vents = [F(k, 10) for k in range(1, 11)]
    runs = {}
    for v in vents:
        runs[v] = b3_run(v, n=n, T=T, exact=exact, cap_mode=cap_mode)
    vstar = None
    for v in vents:
        if runs[v]["n_cascades"] == 0 and all(runs[w]["n_cascades"] == 0 for w in vents if w > v):
            vstar = v
            break
    # transition width: vent span where cascade presence flips (last cascade vent to vstar)
    last_cascade = None
    for v in vents:
        if runs[v]["n_cascades"] > 0:
            last_cascade = v
    width = None
    if vstar is not None and last_cascade is not None:
        width = vstar - last_cascade
    return dict(runs=runs, vstar=vstar, last_cascade=last_cascade, width=width)


# ---------------------------------------------------------------- B4
def b4_run(vent_enabled=True, n=41, T=200, exact=False):
    f = Field(n=n, exact=exact)
    for y in range(n):
        for x in range(n):
            f.h[y][x] = num(2, exact)
    c = n // 2
    mask = [[abs(x - c) <= 1 and abs(y - c) <= 1 for x in range(n)] for y in range(n)]
    drive = num(1, exact)
    vr = num(2, exact)
    pf = num(PARAMS["perturb_frac"], exact)
    center_hist, ring_hist, flux_hist = [], [], []
    profiles = {}
    vent_events_center = 0
    for t in range(T):
        rec, tv, info = f.step(vr, drive, drive_mask=mask, vent_enabled=vent_enabled)
        vg = info.get("vented_grid")
        # outward flux: perturbation delivered from radius<=5 to radius>5
        flux = num(0, exact)
        if vg is not None and vent_enabled:
            for y in range(n):
                for x in range(n):
                    if vg[y][x] > 0 and abs(x - c) + abs(y - c) <= 5:
                        nb = neighbours(x, y, n, n)
                        share = pf * vg[y][x] / num(len(nb), exact)
                        for (nx_, ny_) in nb:
                            if abs(nx_ - c) + abs(ny_ - c) > 5:
                                flux += share
                        if abs(x - c) <= 1 and abs(y - c) <= 1:
                            vent_events_center += 1
        ch = [f.h[y][x] for y in range(n) for x in range(n) if abs(x - c) <= 1 and abs(y - c) <= 1]
        rh = [f.h[y][x] for y in range(n) for x in range(n) if 6 <= abs(x - c) + abs(y - c) <= 8]
        center_hist.append(sum(ch, num(0, exact)) / num(len(ch), exact))
        ring_hist.append(sum(rh, num(0, exact)) / num(len(rh), exact))
        flux_hist.append(flux)
        if t in (0, 49, 99, 149, 199):
            prof = {}
            for r in range(0, 16):
                vals = [f.h[y][x] for y in range(n) for x in range(n)
                        if abs(x - c) + abs(y - c) == r]
                if vals:
                    prof[r] = sum(vals, num(0, exact)) / num(len(vals), exact)
            profiles[t] = prof
    tail = 50
    cmean = sum(center_hist[-tail:], num(0, exact)) / num(tail, exact)
    rmean = sum(ring_hist[-tail:], num(0, exact)) / num(tail, exact)
    fmean = sum(flux_hist[-tail:], num(0, exact)) / num(tail, exact)
    return dict(center_mean=cmean, ring_mean=rmean, flux_mean=fmean,
                center_hist=center_hist, ring_hist=ring_hist, flux_hist=flux_hist,
                profiles=profiles, vent_events_center=vent_events_center, field=f)


# ---------------------------------------------------------------- 3D second cut
def b1_3d(h0, T=30, n=31):
    c = n // 2
    occ = [[[False] * n for _ in range(n)] for _ in range(n)]
    h = [[[0.0] * n for _ in range(n)] for _ in range(n)]
    credit = [[[0.0] * n for _ in range(n)] for _ in range(n)]
    occ[c][c][c] = True
    h[c][c][c] = float(h0)
    dl = 0.1
    for _ in range(T):
        new = []
        for z in range(n):
            for y in range(n):
                for x in range(n):
                    if occ[z][y][x]:
                        continue
                    best = None
                    besth = None
                    for (dx, dy, dz) in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
                        xx, yy, zz = x+dx, y+dy, z+dz
                        if 0 <= xx < n and 0 <= yy < n and 0 <= zz < n and occ[zz][yy][xx]:
                            rate = 1.0 / (1.0 + h[zz][yy][xx])
                            if best is None or rate > best:
                                best, besth = rate, h[zz][yy][xx]
                    if best is not None:
                        credit[z][y][x] += best
                        if credit[z][y][x] >= 1.0:
                            new.append((x, y, z, besth + dl))
        for (x, y, z, hv) in new:
            occ[z][y][x] = True
            h[z][y][x] = hv
    r = 0
    for z in range(n):
        for y in range(n):
            for x in range(n):
                if occ[z][y][x]:
                    r = max(r, abs(x-c)+abs(y-c)+abs(z-c))
    return r
