"""Checks for the Bagel of Honor instrument. Every check carries a plant."""
import copy, sys
sys.path.insert(0, ".")
from bagel import NODES, MENTIONS, read_label, load_by_removal, load_by_closure

fails = []
def bar(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)

# B1: the typo is REAL and out-loads the correct word
b = read_label(NODES, MENTIONS, "bagel"); g = read_label(NODES, MENTIONS, "badge")
bar("B1 bagel REAL load=2", b["reading"] == "REAL" and b["load"] == 2)
bar("B1 badge REAL load=1", g["reading"] == "REAL" and g["load"] == 1)
bar("B1 typo out-loads correct word", b["load"] > g["load"])

# B2: mentions without load read DECORATIVE, never REAL (the plant that must flip B1's rule)
u = read_label(NODES, MENTIONS, "unicorn")
bar("B2 unicorn ABSENT (mentioned, no node)", u["reading"] == "ABSENT" and u["load"] == 0)
plant = copy.deepcopy(NODES)
plant["unicorn"] = {"inputs": [], "goal": False}  # node exists, nothing depends on it
p = read_label(plant, MENTIONS, "unicorn")
bar("B2 plant: mentioned-but-unloaded reads DECORATIVE", p["reading"] == "DECORATIVE" and p["load"] == 0)
bar("B2 plant flips if mentions counted as load", p["mentions"] > 0 and p["reading"] != "REAL")

# B3: two routes agree on every label (removal vs closure)
ok = all(load_by_removal(NODES, n) == load_by_closure(NODES, n) for n in NODES)
bar("B3 removal route == closure route, all labels", ok)

# B4: rewire the ceremony to the correct word — the typo must fall to DECORATIVE
rewired = copy.deepcopy(NODES)
rewired["award"]["inputs"] = ["badge"]; rewired["feast"]["inputs"] = ["badge", "oven"]
r = read_label(rewired, MENTIONS, "bagel")
bar("B4 rewired: bagel DECORATIVE load=0", r["reading"] == "DECORATIVE" and r["load"] == 0)
bar("B4 rewired: badge load rises to 3", read_label(rewired, MENTIONS, "badge")["load"] == 3)

# B5: coverage — every declared node was read (no vacuous pass)
read_n = sum(1 for n in NODES if read_label(NODES, MENTIONS, n)["reading"] in ("REAL", "DECORATIVE", "INERT"))
bar(f"B5 coverage {read_n}/{len(NODES)} nodes read", read_n == len(NODES) and len(NODES) > 0)

print("VERDICT", "PASS" if not fails else f"FAIL {fails}")
sys.exit(1 if fails else 0)
