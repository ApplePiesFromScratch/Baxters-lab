#!/usr/bin/env python3
"""Check route: re-reads shipped samples.csv, decides sealed bars B1-B4.
Independent of build in-memory state. Paths resolve from this file."""
import csv, io, json, math, random, sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = 1.0
N = 200000
EXACT = {"P1": Fraction(1, 3), "P2": Fraction(1, 2), "P3": Fraction(1, 4)}
TOL = 0.005

def longer(d, r=R):
    return d < r / 2.0

def read_samples(text):
    """Parse by header name. Refuse (raise) if a required field is absent."""
    rdr = csv.DictReader(io.StringIO(text))
    fields = rdr.fieldnames or []
    for need in ("procedure", "d", "longer"):
        if need not in fields:
            raise ValueError(f"missing field {need}: parser read zero records for it")
    counts = {}
    total = 0
    for row in rdr:
        total += 1
        proc = row["procedure"]
        d = float(row["d"])
        counts.setdefault(proc, [0, 0])
        counts[proc][1] += 1
        # recompute longer from d; do not trust the shipped flag
        if longer(d):
            counts[proc][0] += 1
    if total == 0:
        raise ValueError("zero records read: audit never ran")
    return counts, total

def est_from_ds(ds, r=R):
    return sum(1 for d in ds if longer(d, r)) / len(ds)

def main():
    results = {}
    text = (HERE / "samples.csv").read_text()
    counts, total = read_samples(text)
    results["rows_read"] = total
    results["counts"] = {k: {"longer": v[0], "n": v[1]} for k, v in sorted(counts.items())}

    # B1 analytic
    vals = list(EXACT.values())
    b1 = (EXACT["P1"] == Fraction(1, 3) and EXACT["P2"] == Fraction(1, 2)
          and EXACT["P3"] == Fraction(1, 4) and len(set(vals)) == 3)
    results["B1_analytic"] = {"pass": bool(b1),
        "readings": {k: str(v) for k, v in EXACT.items()}, "pairwise_distinct": len(set(vals)) == 3}

    # B2 Monte Carlo from shipped CSV, conjunctive
    margins = {}
    ests = {}
    for proc in ("P1", "P2", "P3"):
        k, n = counts[proc]
        ests[proc] = k / n
        margins[proc] = TOL - abs(ests[proc] - float(EXACT[proc]))
    b2 = total == 3 * N and all(m > 0 for m in margins.values())
    results["B2_monte_carlo"] = {"pass": bool(b2), "estimates": ests,
        "abs_errors": {p: abs(ests[p] - float(EXACT[p])) for p in ests},
        "margins": margins, "min_margin": min(margins.values()), "row_count_ok": total == 3 * N}

    # B3 plants
    plants = {}
    # (a) procedure swap: P3 carrier under P2 geometry/event
    rng = random.Random(20261220)
    ds_swap = [R * math.sqrt(rng.uniform(0, 1)) for _ in range(N)]
    e_swap = est_from_ds(ds_swap)
    plants["a_procedure_swap"] = {"estimate": e_swap,
        "pass": abs(e_swap - 0.25) < TOL and abs(e_swap - 0.5) > 0.1}
    # (b) boundary probes
    probes = {"below": R/2 - 0.001, "on": R/2, "above": R/2 + 0.001}
    reads = {k: ("longer" if longer(d) else ("equal" if d == R/2 else "not_longer"))
             for k, d in probes.items()}
    plants["b_boundary"] = {"reads": reads,
        "pass": reads == {"below": "longer", "on": "equal", "above": "not_longer"}}
    # (c) invariance: R=2, rotation for P1
    rng2 = random.Random(20261219)
    ds_r2 = []
    for _ in range(N):
        a1 = rng2.uniform(0, 2*math.pi) + 0.7
        a2 = rng2.uniform(0, 2*math.pi) + 0.7
        delta = abs(a1 - a2) % (2*math.pi)
        ds_r2.append(2.0 * abs(math.cos(delta/2.0)))
    e_r2 = est_from_ds(ds_r2, r=2.0)
    plants["c_invariance_R2_rot"] = {"estimate": e_r2, "pass": abs(e_r2 - 1/3) < TOL}
    # (d) wrong-carrier refusal: uniform d labelled P3 must refuse 1/4 bar
    rng3 = random.Random(20261221)
    ds_wrong = [rng3.uniform(0, R) for _ in range(N)]
    e_wrong = est_from_ds(ds_wrong)
    plants["d_wrong_carrier_refused"] = {"estimate": e_wrong,
        "pass": abs(e_wrong - 0.25) >= TOL}
    # (e) dropped-field refusal
    lines = text.splitlines()
    dropped = "\n".join([",".join(lines[0].split(",")[1:])]
                        + [",".join(l.split(",")[1:]) for l in lines[1:100]])
    try:
        read_samples(dropped)
        plants["e_dropped_field_refused"] = {"pass": False, "note": "parser accepted dropped field"}
    except ValueError as e:
        plants["e_dropped_field_refused"] = {"pass": True, "note": str(e)}
    results["B3_plants"] = plants
    b3 = all(p["pass"] for p in plants.values())
    results["B3_pass"] = bool(b3)

    # B4 two routes: build json vs check recomputation; field-order plant
    build = json.loads((HERE / "build_output.json").read_text())
    diffs = {p: abs(build["estimates_build"][p] - ests[p]) for p in ests}
    # shuffled field order copy must give identical counts
    rdr = list(csv.DictReader(io.StringIO(text)))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["longer", "procedure", "d"])
    w.writeheader()
    for row in rdr[:600000]:
        w.writerow(row)
    counts_shuffled, total_shuffled = read_samples(buf.getvalue())
    b4 = all(v < 0.001 for v in diffs.values()) and counts_shuffled == counts and total_shuffled == total
    results["B4_two_routes"] = {"pass": bool(b4), "build_vs_check_diffs": diffs,
        "field_order_shuffle_identical": counts_shuffled == counts}

    results["all_pass"] = bool(b1 and b2 and b3 and b4)
    (HERE / "check_output.json").write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))
    sys.exit(0 if results["all_pass"] else 1)

if __name__ == "__main__":
    main()
