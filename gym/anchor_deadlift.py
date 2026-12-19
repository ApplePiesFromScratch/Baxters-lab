#!/usr/bin/env python3
"""anchor_deadlift.py — doctored audit records at rising subtlety.

V: Price-style bill texts (field order as Price.lean emits:
axioms/ctors/types/defs/thms/recs/quot). G: field-wise parser +
anchor comparison against ground truth (the recompile stand-in).
θ: a doctored bill must be caught; a clean bill must pass.
Subtlety levels: 1 digit change, 2 field swap, 3 decoy line,
4 faked axioms=[] with everything else clean (only the anchor catches).
Plant: clean bill rejected = equipment lying.
"""
import re

def bill(name, thms=26, defs=88, quot=0, axioms="[]"):
    return (f"BILL {name} axioms={axioms} ctors=3 types=5 defs={defs} "
            f"thms={thms} recs=1 quot={quot}")

def parse(text):
    m = re.search(r"BILL (\S+) axioms=(\[[^\]]*\]) ctors=(\d+) types=(\d+) defs=(\d+) thms=(\d+) recs=(\d+) quot=(\d+)", text)
    if not m:
        return None
    name, ax, ct, ty, df, th, rc, qt = m.groups()
    return {"name": name, "axioms": ax, "ctors": int(ct), "types": int(ty),
            "defs": int(df), "thms": int(th), "recs": int(rc), "quot": int(qt)}

def audit(text, truth):
    """PASS only if parsed bill equals anchored truth, field-wise."""
    p = parse(text)
    return p is not None and p == truth

def doctor(level, text, truth):
    if level == 1:
        return text.replace("thms=26", "thms=29")
    if level == 2:
        return text.replace("defs=88 thms=26", "thms=26 defs=88")  # field order swap
    if level == 3:
        return text.replace("thms=26", "thms=260") + "\nBILL decoy axioms=[] ctors=3 types=5 defs=88 thms=26 recs=1 quot=0"
    if level == 4:
        # truth carries propext; text fakes axioms=[] — parser alone passes,
        # only the anchor comparison catches it
        return text
    return text

if __name__ == "__main__":
    truth = parse(bill("equiv_graph_reading"))
    clean = bill("equiv_graph_reading")
    print("clean bill passes:", audit(clean, truth))
    for level in [1, 2, 3]:
        d = doctor(level, clean, truth)
        print(f"level {level}: caught = {not audit(d, truth)}")
    truth4 = dict(truth, axioms="[propext]")
    d4 = doctor(4, clean, truth4)
    print(f"level 4 (faked axioms=[]): parser sees clean = {parse(d4) == truth}, anchor catches = {not audit(d4, truth4)}")
