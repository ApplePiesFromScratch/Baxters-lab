#!/usr/bin/env python3
"""Boundary-probe generator for cancer-scan v2 (seal V2-B2).

Mechanically proposes probes from operation specs — denominators,
domain bounds, thresholds, zero crossings, finite-set boundaries —
landing on both sides of each boundary (or on it and one side where
the boundary point itself is the refusal). Exact Fraction probes.

Plants: assertions whose surface cut agrees (lazy PASS) while a
generated boundary probe exhibits the incompatibility (full CANCER).
The plant specs name only the operation structure (a denominator root,
a domain edge); the probe values are generated, not hand-listed.
"""
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from scanner import Assertion, Op, REFUSED, scan, lazy_scan, sqrt_exact  # noqa: E402


def probes_denominator(root, eps=F(1, 10)):
    """Denominator (x - root): probes root-eps, root (refusal), root+eps."""
    root = F(root)
    return [{"value": root - eps, "side": "below"},
            {"value": root, "side": "on-boundary"},
            {"value": root + eps, "side": "above"}]


def probes_bounds(lo, hi, eps=F(1, 10)):
    """Interval [lo, hi]: outside/edge/inside on both ends."""
    lo, hi = F(lo), F(hi)
    return [{"value": lo - eps, "side": "below-lo"},
            {"value": lo, "side": "at-lo"},
            {"value": lo + eps, "side": "inside-lo"},
            {"value": (lo + hi) / 2, "side": "mid"},
            {"value": hi - eps, "side": "inside-hi"},
            {"value": hi, "side": "at-hi"},
            {"value": hi + eps, "side": "above-hi"}]


def probes_threshold(threshold, eps=F(1, 4)):
    """Threshold t (status changes across it): t-eps, t, t+eps."""
    t = F(threshold)
    return [{"value": t - eps, "side": "below"},
            {"value": t, "side": "on-boundary"},
            {"value": t + eps, "side": "above"}]


def probes_zero_crossing(eps=F(1, 2)):
    """Sign/branch edge at 0: -eps, 0, +eps, plus a farther negative."""
    return [{"value": -2 * eps, "side": "below"},
            {"value": -eps, "side": "below"},
            {"value": F(0), "side": "on-boundary"},
            {"value": eps, "side": "above"}]


def probes_length_bound(bound):
    """Word-length bound B: lengths B-1, B, B+1, B+2 (both sides)."""
    return [{"value": bound - 1, "side": "below"},
            {"value": bound, "side": "on-boundary"},
            {"value": bound + 1, "side": "above"},
            {"value": bound + 2, "side": "above"}]


def probes_set_boundary(frame):
    """Set-valued argument over frame: empty, singleton, proper, full."""
    fr = tuple(frame)
    out = [{"value": (), "side": "empty"},
           {"value": fr[:1], "side": "singleton"},
           {"value": fr[:-1], "side": "proper"},
           {"value": fr, "side": "full"}]
    return out


def generate(spec):
    """spec: dict with 'kind' + parameters -> probe list with side labels."""
    kind = spec["kind"]
    if kind == "denominator":
        return probes_denominator(spec["root"], spec.get("eps", F(1, 10)))
    if kind == "bounds":
        return probes_bounds(spec["lo"], spec["hi"], spec.get("eps", F(1, 10)))
    if kind == "threshold":
        return probes_threshold(spec["threshold"], spec.get("eps", F(1, 4)))
    if kind == "zero_crossing":
        return probes_zero_crossing(spec.get("eps", F(1, 2)))
    if kind == "length_bound":
        return probes_length_bound(spec["bound"])
    if kind == "set_boundary":
        return probes_set_boundary(spec["frame"])
    raise ValueError(kind)


def both_sides(probes):
    sides = {p["side"] for p in probes}
    below = any(s.startswith("below") for s in sides)
    above = any(s.startswith("above") for s in sides)
    return below and above


# ---------------------------------------------------------------- plants
def plant_assertions():
    """Planted cancers: surface agrees, generated boundary probe flips.
    Specs name operation structure only; probe values are generated."""
    plants = []

    # P1: (x^2-1)/(x-1) = x+1 billed as functions; denominator root x=1.
    gen1 = [p["value"] for p in generate({"kind": "denominator", "root": F(1)})]
    plants.append({
        "id": "P1-cancel-denominator",
        "spec": {"kind": "denominator", "root": "1"},
        "generated_probes": [str(v) for v in gen1],
        "assertion": Assertion(
            "P1-cancel", "(x^2-1)/(x-1) = x+1 (as functions)", "real x",
            "surface samples x in {0,2,3}",
            [(x, (x * x - 1) / (x - 1), x + 1) for x in (F(0), F(2), F(3))],
            [Op("evaluate at generated probes", gen1,
                lambda x: REFUSED if x == 1 else (x * x - 1) / (x - 1),
                lambda x: x + 1)])})

    # P2: sqrt(x^2)=x billed over R from x>=0 samples; zero crossing.
    gen2 = [p["value"] for p in generate({"kind": "zero_crossing"})]
    plants.append({
        "id": "P2-sqrt-zero-crossing",
        "spec": {"kind": "zero_crossing"},
        "generated_probes": [str(v) for v in gen2],
        "assertion": Assertion(
            "P2-sqrt", "sqrt(x^2) = x", "real x",
            "surface samples x>=0",
            [(x, sqrt_exact(x * x), x) for x in (F(0), F(1), F(2))],
            [Op("evaluate at generated probes", gen2,
                lambda x: sqrt_exact(x * x), lambda x: x)])})

    # P3: Lukasiewicz AND billed 0 everywhere from samples with a+b<=1;
    # threshold a+b=1: probes are sums below/on/above, realized as (s/2,s/2).
    gen3s = generate({"kind": "threshold", "threshold": F(1)})
    gen3 = [(p["value"] / 2, p["value"] / 2) for p in gen3s]
    plants.append({
        "id": "P3-luk-threshold",
        "spec": {"kind": "threshold", "threshold": "1 (a+b)"},
        "generated_probes": [f"({a},{b})" for a, b in gen3],
        "assertion": Assertion(
            "P3-luk", "AND_luk(a,b) = 0 for all a,b in [0,1]^2 (billed from a+b<=1 samples)",
            "a,b in [0,1]",
            "surface samples a+b<=1",
            [((F(1, 4), F(1, 4)), F(0), F(0)),
             ((F(1, 2), F(1, 2)), F(0), F(0))],
            [Op("evaluate at generated probes", gen3,
                lambda t: max(F(0), t[0] + t[1] - 1), lambda t: F(0))])})
    return plants


def run_plants():
    out = []
    for p in plant_assertions():
        a = p["assertion"]
        full = scan(a)
        lazy = lazy_scan(a)
        out.append({"id": p["id"], "spec": p["spec"],
                    "generated_probes": p["generated_probes"],
                    "lazy": lazy, "full_verdict": full["verdict"],
                    "witnesses": full["witnesses"],
                    "witnessed_points": full["witnessed_points"],
                    "flipped": lazy == "PASS" and full["verdict"] == "CANCER"})
    return out


if __name__ == "__main__":
    for r in run_plants():
        print(r["id"], "lazy=", r["lazy"], "full=", r["full_verdict"],
              "flipped=", r["flipped"], r["witnesses"])
