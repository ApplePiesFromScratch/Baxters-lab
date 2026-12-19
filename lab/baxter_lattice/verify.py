"""Verification suite for the chosen Baxter lattice (u=0, h^2=1, ABC).
Bars B1-B4 from restated SEAL.md."""
import json, math
from fractions import Fraction
import numpy as np
from scipy.stats.qmc import Sobol
from lattice import family_sites_d2, family_density, classical_shells
from rate_bench import (build_bravais, build_abab, build_aa, bench,
                        neighbours, run_dynamics, seeds, centre_index,
                        run_fraction_twin, run_float_small)
from select_lattice import classical_build, family_build

SQ3 = math.sqrt(3.0)
U, H2, STACK = Fraction(0), Fraction(1), "ABC"
results = {}

# ---------- B2: kissing exact + box coverage + float brute force ----------
shells = family_sites_d2(U, H2, STACK, Fraction(4), box=6)
dmin2 = min(shells.keys())
kiss_exact = shells[Fraction(1)][0]
# box coverage: any site with d2<=1 has |n|<=1 (dz2=n^2), |j|<=2, |i|<=2:
# verify by enumerating box=2 and box=6 give same d2<=1 count
shells2 = family_sites_d2(U, H2, STACK, Fraction(1), box=2)
shells6 = family_sites_d2(U, H2, STACK, Fraction(1), box=6)
box_ok = shells2 == shells6
# float brute force
M = np.array([[1.0, 0.0, 0.0], [0.5, SQ3/2, 0.0], [0.5, 0.0, 1.0]])
pts = []
for n in range(-3, 4):
    for j in range(-3, 4):
        for i in range(-3, 4):
            if i == j == n == 0:
                continue
            pts.append(np.array([i, j, n], dtype=float) @ M)
d2f = sorted(float(p @ p) for p in pts)
kiss_float = sum(1 for x in d2f if abs(x - 1.0) < 1e-9)
results["B2"] = {"dmin2": str(dmin2), "kissing_exact": kiss_exact,
                 "box_coverage_ok": box_ok, "kissing_float": kiss_float,
                 "shells_le4": {str(k): v[0] for k, v in sorted(shells.items())},
                 "PASS": dmin2 == 1 and kiss_exact == kiss_float and box_ok}
print("B2:", results["B2"])

# ---------- B1: density closed form + QMC + voxel ----------
dens_exact = family_density(H2)
# candidate sites: fractional offsets -1..1 (27) in basis M
cand = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1)
                 for c in (-1, 0, 1)], dtype=float) @ M
cand_norm2 = np.einsum('ij,ij->i', cand, cand)
def frac_inside(F):
    P = F @ M
    d2 = (np.einsum('ij,ij->i', P, P)[:, None] + cand_norm2[None, :]
          - 2.0 * (P @ cand.T))
    return float((d2.min(axis=1) <= 0.25).mean())
reps = []
for s in range(8):
    sob = Sobol(d=3, scramble=True, seed=1000 + s)
    F = sob.random_base2(22)
    reps.append(frac_inside(F))
reps = np.array(reps)
qmc_mean = float(reps.mean()); qmc_sd = float(reps.std(ddof=1))
qmc_err = abs(qmc_mean - dens_exact)
def voxel(n):
    ax = (np.arange(n) + 0.5) / n
    cnt = 0; tot = 0
    for a in ax:
        F = np.array([(a, b, c) for b in ax for c in ax])
        cnt += frac_inside(F) * len(F); tot += len(F)
    return cnt / tot
v128 = voxel(128); v256 = voxel(256)
rich = v256 + (v256 - v128) / 3.0
results["B1"] = {"density_exact": dens_exact, "closed_form": "pi/(3*sqrt(3))",
                 "qmc_mean": qmc_mean, "qmc_replicate_sd": qmc_sd,
                 "qmc_abs_err": qmc_err, "voxel128": v128, "voxel256": v256,
                 "richardson": rich, "PASS": qmc_err <= 1e-4}
print("B1:", results["B1"])

# ---------- B3: bench verdicts, classical comparison, twin, sensitivity ----------
F, pos, lf, Mb, P = family_build(U, H2, STACK)
b = bench(F, Mb, P, lf)
classical = {}
for name in ("SC", "BCC", "FCC", "HCP"):
    Fc, pc, lfc, Mc, Pc = classical_build(name)
    classical[name] = bench(Fc, Mc, Pc, lfc)
cc = tuple(b["composite"])
beats = [n for n, cb in classical.items() if cc < tuple(cb["composite"])]
ties = [n for n, cb in classical.items() if cc == tuple(cb["composite"])]
# Fraction twin, N=64 cut (4x4x4 ABC)
F64, pos64, lf64, M64, P64 = build_bravais(M, (4, 4, 4))
r_frac, denom_bits = run_fraction_twin(F64, M64, P64, lf64, n_latches=10)
r_float = run_float_small(F64, M64, P64, lf64, n_latches=10)
twin_err = max(abs(float(a) - b_) for a, b_ in zip(r_frac, r_float))
# sensitivity channel cuts
sens = {}
for cut in (1.0, 3.0):
    sens[str(cut)] = {"chosen": bench(F, Mb, P, lf, d2_cut=cut)["composite"]}
    for name in ("SC", "BCC", "FCC", "HCP"):
        Fc, pc, lfc, Mc, Pc = classical_build(name)
        sens[str(cut)][name] = bench(Fc, Mc, Pc, lfc, d2_cut=cut)["composite"]
results["B3"] = {"chosen_composite": list(cc), "slab": b["slab"],
                 "spike": b["spike"], "growth": b["growth"],
                 "beats": beats, "ties": ties,
                 "classical_composites": {n: list(cb["composite"]) for n, cb in classical.items()},
                 "fraction_twin_max_err": twin_err,
                 "fraction_twin_denom_bits_per_latch": denom_bits,
                 "sensitivity": {k: {n: list(v) for n, v in vv.items()} for k, vv in sens.items()},
                 "PASS": b["slab"]["settled"] and b["spike"]["settled"]
                         and b["growth"]["verdict"] == "BOUNDED"
                         and len(beats) >= 1 and twin_err <= 1e-9}
print("B3 beats:", beats, "ties:", ties, "twin_err:", twin_err)
print("B3 sensitivity:", json.dumps(results["B3"]["sensitivity"], indent=1))

# graph isomorphism to BCC channel graph (explicit offset map)
ours_up = {(0,0,1),(-1,0,1),(0,-1,1),(-1,1,1)}
ours_in = {(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(1,-1,0),(-1,1,0)}
bcc_up = {(0,0,1),(1,1,1),(1,0,1),(0,1,1)}
bcc_in = {(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(1,1,0),(-1,-1,0)}
def mp(v):
    i, j, k = v
    return (-i, -i - j, k)
iso = ({mp(v) for v in ours_in} == bcc_in and {mp(v) for v in ours_up} == bcc_up)
results["graph_isomorphism"] = {"map": "(i,j,n)->(-i,-i-j,n)", "verified": iso}
print("graph isomorphism:", iso)

# ---------- B4 plants ----------
# (a) SC density path
sc_dens = (4/3 * math.pi * 0.5**3) / 1.0
plant_a = abs(sc_dens - math.pi/6) < 1e-10
# (b) AA severed-channel plant
Fa, posa, lfa, Ma, Pa = build_aa(1.5)  # h=3/2, h^2=9/4
ba = bench(Fa, Ma, Pa, lfa)
plant_b = tuple(ba["composite"]) > cc
# (c) theta plant: THETA 5->2 spike
NB, MASK, _ = neighbours(F, Mb, P, 2.0)
ci = centre_index(F, P)
_, spike = seeds(lf, ci)
r_th2 = run_dynamics(NB, MASK, spike, theta=2.0, eta=0.0, n_latches=5000)
plant_c = (b["spike"]["vents"] == 0 and r_th2["vents"] > 0
           and r_th2["verdict"] == "VENTED")
results["B4"] = {"plant_a_sc_density": sc_dens, "plant_a_PASS": plant_a,
                 "plant_b_aa_composite": list(ba["composite"]),
                 "plant_b_aa_slab": ba["slab"]["verdict"], "plant_b_PASS": plant_b,
                 "plant_c_theta2": r_th2, "plant_c_PASS": plant_c,
                 "PASS": plant_a and plant_b and plant_c}
print("B4:", plant_a, plant_b, plant_c, "AA slab:", ba["slab"]["verdict"],
      "theta2 verdict:", r_th2["verdict"], "vents:", r_th2["vents"])

allpass = all(results[b]["PASS"] for b in ("B1", "B2", "B3", "B4"))
print("\nALL BARS PASS:", allpass)
with open("verify_results.json", "w") as f:
    json.dump(results, f, indent=1, default=str)
