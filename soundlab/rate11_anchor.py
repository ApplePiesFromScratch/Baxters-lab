"""Second-route anchor for RATE v11: re-read the frozen twin config
from rate11_twin.json through the v10 procedures and reproduce the
run's readings. Run from /tmp so the route differs from the run's."""
import json, sys
from pathlib import Path
import importlib.util

lab = Path.home() / "workspace/Baxters-lab/soundlab"
spec = importlib.util.spec_from_file_location("rate_wave10", lab / "rate_wave10.py")
rw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rw)

d = json.loads((lab / "rate11_twin.json").read_text())
twin = (d["f0"], [tuple(p) for p in d["places"]])
rd = rw.readings(twin)
g1, g2, fl = rw.wave_agree(rd, "G1"), rw.wave_agree(rd, "G2"), rw.flow_agree(rd)
print(f"anchor re-read: G1={g1:.6f} G2={g2:.6f} flow={fl:.6f}")
print(f"run recorded:   G1={d['g1']:.6f} G2={d['g2']:.6f} flow={d['flow']:.6f}")
ok = abs(g1 - d["g1"]) < 1e-6 and abs(g2 - d["g2"]) < 1e-6 and abs(fl - d["flow"]) < 1e-6
print("ANCHOR", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
