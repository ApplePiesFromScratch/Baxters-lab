"""RATE-native propagation bench (SEAL.md restated). PL load mechanics:
demand = own load + drag (mean coupled loads); speed = support/(support
+demand), support=1; outflow = speed*r; moved load accrues (1+eta);
theta reconfigure vents load above THETA to a ledger (counted refusals).

Torus supercells, N=512 carriers for every lattice. Channels d^2 <= cut.
"""
import numpy as np
from fractions import Fraction

SQ3 = np.sqrt(3.0)


# ---------- supercell builders: return (positions (N,3), layer_frac (N,),
# neighbour index builder via fractional offsets) ----------
# Representation: sites have fractional coords F (N,3) in basis B (3x3,
# columns are basis vectors), periods P (3,). Neighbour candidates:
# fractional offsets O (M,3); delta_pos = O @ B.T ... B columns: pos = F @ B.T
# where B rows? Use pos = F @ M where M rows are basis vectors.

def build_bravais(M, periods):
    """M: 3x3 rows = primitive basis vectors. periods: (nx,ny,nz)."""
    nx, ny, nz = periods
    F = np.array([(i, j, k) for k in range(nz) for j in range(ny)
                  for i in range(nx)], dtype=float)
    pos = F @ M
    layer_frac = F[:, 2] / nz
    return F, pos, layer_frac, M, np.array(periods, dtype=float)


def build_abab(u: float, h: float, dims=(8, 8, 4)):
    """dims: (ni, nj, ncells_z); N = ni*nj*ncells*2. Basis rows:
    a1=(1,0,0), a2=(1/2,sqrt3/2,0), a3=(0,0,2h). Site frac:
    (i + s*(1/2-u), j + s*2u, c + s/2), s in {0,1}."""
    ni, nj, nc = dims
    M = np.array([[1.0, 0.0, 0.0], [0.5, SQ3 / 2, 0.0], [0.0, 0.0, 2 * h]])
    F = []
    layer = []
    for c in range(nc):
        for s in (0, 1):
            for j in range(nj):
                for i in range(ni):
                    F.append((i + s * (0.5 - u), j + s * 2 * u, c + s / 2))
                    layer.append((2 * c + s) / (2 * nc))
    F = np.array(F)
    pos = F @ M
    periods = np.array([ni, nj, nc], dtype=float)
    return F, pos, np.array(layer), M, periods


def build_aa(h: float, dims=(8, 8, 8)):
    """Atop stacking plant: layers offset (0,0), spacing h. Bravais basis
    a1, a2, (0,0,h)."""
    M = np.array([[1.0, 0.0, 0.0], [0.5, SQ3 / 2, 0.0], [0.0, 0.0, h]])
    return build_bravais(M, dims)


def neighbours(F, M, periods, d2_cut=2.0, off_range=2):
    """Neighbour indices via fractional offsets with min-image wrap.
    Returns NB (N,K) padded with self, MASK (N,K) bool."""
    N = len(F)
    offs = []
    R = off_range
    for a in range(-R, R + 1):
        for b in range(-R, R + 1):
            for c in range(-R, R + 1):
                if a == b == c == 0:
                    continue
                offs.append((a, b, c))
    offs = np.array(offs, dtype=float)
    # candidate fractional positions for site 0-relative: we need, for each
    # site, all sites whose frac differs by a wrapped offset. Build lookup:
    # map rounded frac (x2 grid to handle halves/quarters) -> index.
    # Simpler robust route: KD-tree-free brute force with min image:
    # delta_frac = F[None,:,:] - F[:,None,:]; wrap to [-P/2,P/2); pos diff.
    # N=512: 512x512x3 fine.
    D = F[None, :, :] - F[:, None, :]
    D = D - periods * np.round(D / periods)
    P = D @ M
    d2 = np.einsum('ijk,ijk->ij', P, P)
    np.fill_diagonal(d2, np.inf)
    mask_full = d2 <= d2_cut + 1e-9
    K = int(mask_full.sum(axis=1).max())
    NB = np.zeros((N, K), dtype=int)
    MASK = np.zeros((N, K), dtype=bool)
    for i in range(N):
        idx = np.nonzero(mask_full[i])[0]
        NB[i, :len(idx)] = idx
        MASK[i, :len(idx)] = True
        NB[i, len(idx):] = i
    return NB, MASK, d2


def run_dynamics(NB, MASK, r0, theta=5.0, eta=0.0, n_latches=5000,
                 eps=1e-9, growth=False):
    N = len(r0)
    k = MASK.sum(axis=1).astype(float)
    r = r0.copy()
    vents = 0
    ledger = 0.0
    peak_demand = 0.0
    peak_load_prevent = 0.0
    settle_latch = None
    vent_history = []
    peak_history = []
    r_prev2 = None
    period2 = False
    for t in range(1, n_latches + 1):
        neigh_mean = (r[NB] * MASK).sum(axis=1) / k
        demand = r + neigh_mean
        peak_demand = max(peak_demand, float(demand.max()))
        speed = 1.0 / (1.0 + demand)
        outflow = speed * r
        inflow = ((outflow * (1.0 + eta) / k)[NB] * MASK).sum(axis=1)
        r_new = r - outflow + inflow
        peak_load_prevent = max(peak_load_prevent, float(r_new.max()))
        excess = np.clip(r_new - theta, 0.0, None)
        nv = int((excess > 0).sum())
        vents += nv
        ledger += float(excess.sum())
        r_new = r_new - excess
        vent_history.append(nv)
        peak_history.append(float(r_new.max()))
        dr = float(np.abs(r_new - r).max())
        if r_prev2 is not None and float(np.abs(r_new - r_prev2).max()) < eps and dr >= eps:
            period2 = True
        r_prev2 = r
        r = r_new
        if dr < eps and nv == 0 and float(r.max() - r.min()) < 1e-6:
            settle_latch = t
            break
    settled = settle_latch is not None
    if growth:
        last = vent_history[-100:]
        prev = vent_history[-200:-100]
        rate_last = sum(last) / max(len(last), 1)
        rate_prev = sum(prev) / max(len(prev), 1)
        bounded = rate_last <= rate_prev * 1.5 + 1e-9
        verdict = "BOUNDED" if bounded else "CASCADE"
        return {"verdict": verdict, "vents_total": vents, "ledger": ledger,
                "peak_demand": peak_demand, "peak_load_prevent": peak_load_prevent,
                "vent_rate_last100": rate_last, "vent_rate_prev100": rate_prev,
                "final_max_r": float(r.max()), "final_min_r": float(r.min())}
    verdict = "UNSETTLED" if not settled else ("CLEAN" if vents == 0 else "VENTED")
    return {"verdict": verdict, "vents": vents, "ledger": ledger,
            "peak_demand": peak_demand, "peak_load_prevent": peak_load_prevent,
            "settle_latch": settle_latch if settled else n_latches + 5000,
            "settled": settled, "period2": period2,
            "final_max_r": float(r.max()), "final_min_r": float(r.min()),
            "final_spread": float(r.max() - r.min())}


def seeds(layer_frac, centre_idx):
    N = len(layer_frac)
    slab = np.where(layer_frac < 0.5, 6.0, 0.0)
    spike = np.zeros(N); spike[centre_idx] = 4.0
    return slab, spike


def centre_index(F, periods):
    target = periods / 2.0
    d = np.abs(F - target).sum(axis=1)
    return int(np.argmin(d))


def bench(F, M, periods, layer_frac, d2_cut=2.0, theta=5.0):
    NB, MASK, d2 = neighbours(F, M, periods, d2_cut)
    ci = centre_index(F, periods)
    slab, spike = seeds(layer_frac, ci)
    rs = run_dynamics(NB, MASK, slab, theta=theta, eta=0.0, n_latches=5000)
    rp = run_dynamics(NB, MASK, spike, theta=theta, eta=0.0, n_latches=5000)
    rg = run_dynamics(NB, MASK, spike, theta=theta, eta=1/16, n_latches=600, growth=True)
    unsettled = int(not rs["settled"]) + int(not rp["settled"])
    composite = (unsettled, rs["vents"], round(rs["peak_demand"], 9),
                 rs["settle_latch"], rp["settle_latch"],
                 round(rp["peak_demand"], 9))
    return {"slab": rs, "spike": rp, "growth": rg, "composite": composite,
            "k_mean": float(MASK.sum(axis=1).mean()), "N": len(F)}


# ---------- exact Fraction twin (small cut) ----------
def run_fraction_twin(F, M, periods, layer_frac, n_latches=10, theta=Fraction(5)):
    """Exact dynamics with Fractions. Neighbour lists from float geometry
    (geometry reading), dynamics exact. Returns (r, max_denominator_bits).
    Denominator bits roughly double per latch (geometric load growth in
    the exact carrier) — reported as a reading."""
    NB, MASK, _ = neighbours(F, M, periods, 2.0)
    N = len(F)
    slab, _ = seeds(layer_frac, centre_index(F, periods))
    r = [Fraction(int(x)) for x in slab]
    neigh = [[int(NB[i, t]) for t in range(NB.shape[1]) if MASK[i, t]]
             for i in range(N)]
    bits = []
    for _ in range(n_latches):
        demand = [r[i] + sum(r[j] for j in neigh[i]) / len(neigh[i])
                  for i in range(N)]
        outflow = [r[i] / (1 + demand[i]) for i in range(N)]
        r_new = []
        for i in range(N):
            inflow = sum(outflow[j] / len(neigh[j]) for j in neigh[i])
            val = r[i] - outflow[i] + inflow
            if val > theta:
                val = theta
            r_new.append(val)
        r = r_new
        bits.append(max(x.denominator.bit_length() for x in r))
    return r, bits


def run_float_small(F, M, periods, layer_frac, n_latches=20):
    NB, MASK, _ = neighbours(F, M, periods, 2.0)
    slab, _ = seeds(layer_frac, centre_index(F, periods))
    k = MASK.sum(axis=1).astype(float)
    r = slab.copy()
    for _ in range(n_latches):
        demand = r + (r[NB] * MASK).sum(axis=1) / k
        outflow = r / (1.0 + demand)
        inflow = ((outflow / k)[NB] * MASK).sum(axis=1)
        r = r - outflow + inflow
        r = np.clip(r, None, 5.0)
    return r
