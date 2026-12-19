"""Second-route anchor for RATE v12: re-read frozen twin + B1 configs
from rate12_twin.json through v10 procedures. Run from /tmp."""
import json, sys
from pathlib import Path
import importlib.util
lab = Path.home() / "workspace/Baxters-lab/soundlab"
spec = importlib.util.spec_from_file_location("rate_wave10", lab / "rate_wave10.py")
rw = importlib.util.module_from_spec(spec); spec.loader.exec_module(rw)
d = json.loads((lab / "rate12_twin.json").read_text())
twin = (d["f0"], [tuple(p) for p in d["places"]])
rd = rw.readings(twin)
g1, g2, fl = rw.wave_agree(rd, "G1"), rw.wave_agree(rd, "G2"), rw.flow_agree(rd)
print(f"twin anchor re-read: G1={g1:.6f} G2={g2:.6f} flow={fl:.6f}")
print(f"run recorded:        G1={d['g1']:.6f} G2={d['g2']:.6f} flow={d['flow']:.6f}")
ok = abs(g1-d["g1"])<1e-6 and abs(g2-d["g2"])<1e-6 and abs(fl-d["flow"])<1e-6
b1 = (d["b1_cfg"]["f0"], [tuple(p) for p in d["b1_cfg"]["places"]])
rd1 = rw.readings(b1)
g1b, g2b, flb = rw.wave_agree(rd1,"G1"), rw.wave_agree(rd1,"G2"), rw.flow_agree(rd1)
print(f"B1 anchor re-read: G1={g1b:.6f} G2={g2b:.6f} flow={flb:.6f} (recorded {d['b1_g1']:.6f}/{d['b1_g2']:.6f}/{d['b1_flow']:.6f})")
ok = ok and abs(g1b-d["b1_g1"])<1e-6 and abs(g2b-d["b1_g2"])<1e-6 and abs(flb-d["b1_flow"])<1e-6
print("ANCHOR", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
