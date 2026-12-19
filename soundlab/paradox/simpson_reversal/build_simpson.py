"""Build route (floats): write the sealed table and first-route readings."""
import csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = [  # treatment, stratum, successes, attempts (sealed 2543549)
    ("A", "mild", 80, 100), ("B", "mild", 9, 10),
    ("A", "severe", 2, 10), ("B", "severe", 30, 100),
]
with open(os.path.join(HERE, "table.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["treatment", "stratum", "successes", "attempts"])
    w.writerows(TABLE)
rate = {(t, s): k / n for t, s, k, n in TABLE}
pooled = {t: sum(k for tt, s, k, n in TABLE if tt == t) / sum(n for tt, s, k, n in TABLE if tt == t) for t in "AB"}
out = {"rates": {f"{t}_{s}": rate[(t, s)] for t in "AB" for s in ("mild", "severe")},
       "pooled": pooled,
       "B1_float": bool(rate[("B","mild")] > rate[("A","mild")] and rate[("B","severe")] > rate[("A","severe")] and pooled["A"] > pooled["B"])}
json.dump(out, open(os.path.join(HERE, "build_output.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
