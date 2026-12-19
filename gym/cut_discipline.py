#!/usr/bin/env python3
"""cut_discipline.py — name the cut before trusting the reading (S6).

Built 2026-12-15 for school lesson 06. CUT-SLIP hit 4 on 2026-12-14:
four times two cuts were read as one. This equipment makes the cut a
value that travels with every reading, and refuses comparisons across
cuts unless a named, priced bridge (migration) is declared.

V: readings = (value, cut). A cut names: domain (values allowed),
maps (operations allowed), surface (where the reading was taken:
lab / desktop / phone / headset / file-version), recovery (any
exactness-restoring step included, with its cap), grid (the declared
search/coverage cut).
G: tag, compare, bridge. θ: compare across differing cuts is REFUSED
(a reading, not a crash); an undeclared cut is REFUSED; a bridge must
name what it buys and its price, or it is refused too.

Sealed bars (written before first run, RIGOR 2):
 B1 clean same-cut compare passes.
 B2 the four historical CUT-SLIP cases are each REFUSED:
    (a) float cut secretly including rational recovery (gym S4),
    (b) coverage floor built for a remembered family vs declared cut
        (playground Exp C),
    (c) reading taken on file v2 applied to v3 base (VR overwrite),
    (d) DOM-button gauge reading claimed for headset surface (VR S5).
 B3 a bridged compare passes only with a named bridge carrying a
    price; an unnamed/unpriced bridge is REFUSED (plant).
 B4 a reading with no cut declared is REFUSED (plant: strip the cut).
 B5 non-vacuity: the checker must actually compare — clean compares
    counted >= 3 and refusals counted >= 6, else FAIL (B12 lesson:
    fails-closed is not ran).
Falsifier: any B2 case passing as a clean compare, or B1/B3-clean
refused. Tier: EMPIRICAL (four historical cases + plants).
"""
from fractions import Fraction

REFUSED = "REFUSED"

class Cut:
    FIELDS = ("domain", "maps", "surface", "recovery", "grid")
    def __init__(self, domain, maps, surface, recovery="none", grid="declared"):
        self.domain, self.maps, self.surface = domain, maps, surface
        self.recovery, self.grid = recovery, grid
    def key(self):
        return tuple(getattr(self, f) for f in self.FIELDS)
    def diff(self, other):
        return [f for f in self.FIELDS if getattr(self, f) != getattr(other, f)]
    def __repr__(self):
        return "Cut(" + ", ".join(f"{f}={getattr(self, f)}" for f in self.FIELDS) + ")"

class Reading:
    def __init__(self, value, cut):
        self.value, self.cut = value, cut  # cut may be None (plant B4)

class Bridge:
    """A named migration between cuts. Must say what it buys + price."""
    def __init__(self, name, buys, price):
        self.name, self.buys, self.price = name, buys, price
    def valid(self):
        return bool(self.name and self.buys and self.price is not None)

def compare(a, b, bridge=None):
    """Return ('OK', equal_bool) or (REFUSED, reason)."""
    if a.cut is None or b.cut is None:
        return REFUSED, "undeclared cut: a reading without its cut is not comparable"
    d = a.cut.diff(b.cut)
    if not d:
        return "OK", a.value == b.value
    if bridge is None:
        return REFUSED, f"cuts differ on {d}: {a.cut!r} vs {b.cut!r}"
    if not bridge.valid():
        return REFUSED, "bridge unnamed or unpriced: a migration must name what it buys and its price"
    return "OK", a.value == b.value

# --- the four historical cases, as sealed plants -----------------------
def historical_cases():
    exact = Cut("Fraction", "exact-ops", "lab")
    cases = {}
    # (a) S4: "float" reading that secretly included rational recovery
    float_claimed = Cut("float64", "float-ops", "lab", recovery="none")
    float_actual  = Cut("float64", "float-ops", "lab", recovery="rational(cap=1e12)")
    cases["a_float_recovery"] = (Reading(Fraction(1, 9), float_actual),
                                 Reading(Fraction(1, 9), float_claimed))
    # (b) Exp C: floor designed for remembered boundary family, read on declared cut
    declared = Cut("int", "probe", "lab", grid="declared[0..100]")
    family   = Cut("int", "probe", "lab", grid="remembered-boundary-family")
    cases["b_floor_family"] = (Reading(43, family), Reading(38, declared))
    # (c) VR overwrite: reading taken on v2 file, applied over v3 base
    v2 = Cut("html", "edit", "file-v2")
    v3 = Cut("html", "edit", "file-v3")
    cases["c_file_version"] = (Reading("stations-1-3", v2), Reading("stations-1-7", v3))
    # (d) S5 gauge: DOM button reading claimed inside headset
    dom = Cut("webxr", "gauge-flip", "desktop-DOM")
    hmd = Cut("webxr", "gauge-flip", "headset-immersive")
    cases["d_dom_vs_headset"] = (Reading("flipped", dom), Reading("flipped", hmd))
    return cases

def run():
    out, counts = {}, {"ok": 0, "refused": 0}
    def tally(r):
        counts["ok" if r[0] == "OK" else "refused"] += 1
        return r
    lab = Cut("Fraction", "exact-ops", "lab")
    # B1 clean same-cut
    out["B1_clean"] = tally(compare(Reading(Fraction(2, 3), lab), Reading(Fraction(2, 3), lab)))
    out["B1_clean_unequal"] = tally(compare(Reading(Fraction(2, 3), lab), Reading(Fraction(1, 9), lab)))
    # B2 historical
    out["B2"] = {k: tally(compare(a, b)) for k, (a, b) in historical_cases().items()}
    # B3 bridge: float -> exact via rational recovery, named + priced
    fl = Cut("float64", "float-ops", "lab")
    bridge = Bridge("rational-recovery", "exactness while denominator <= cap", "cap 1e12; err 4.6e-13 at 4e12")
    out["B3_bridged"] = tally(compare(Reading(Fraction(1, 9), fl), Reading(Fraction(1, 9), lab), bridge))
    out["B3_unpriced_plant"] = tally(compare(Reading(Fraction(1, 9), fl), Reading(Fraction(1, 9), lab),
                                              Bridge("recovery", "exactness", None)))
    # B4 stripped cut plant
    out["B4_stripped_plant"] = tally(compare(Reading(Fraction(1, 9), None), Reading(Fraction(1, 9), lab)))
    # extra clean compares for B5 non-vacuity (same cut, varied values)
    for v in [Fraction(0), Fraction(-3, 7), Fraction(51)]:
        tally(compare(Reading(v, lab), Reading(v, lab)))
    out["counts"] = counts
    out["pass"] = (
        out["B1_clean"] == ("OK", True) and out["B1_clean_unequal"] == ("OK", False)
        and all(v[0] == REFUSED for v in out["B2"].values()) and len(out["B2"]) == 4
        and out["B3_bridged"][0] == "OK" and out["B3_unpriced_plant"][0] == REFUSED
        and out["B4_stripped_plant"][0] == REFUSED
        and counts["ok"] >= 3 and counts["refused"] >= 6)
    return out

if __name__ == "__main__":
    r = run()
    for k, v in r.items():
        print(k, "->", v)
    print("S6 cut discipline:", "PASS" if r["pass"] else "FAIL")
