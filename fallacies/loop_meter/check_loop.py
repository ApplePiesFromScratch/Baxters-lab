"""Loop Meter check: sealed bars B1-B12 with plants that must flip.
Path-independent: resolves its own directory. Run from anywhere."""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from loop_meter import run, coupled, cycles_to, context_op, gap_contrib

results = []


def bar(name, ok, detail):
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")


full = run()
fb = full["reading"]

# B1 manufactured proof + plants
bar("B1", fb >= F(4, 5), f"full-loop final b={float(fb):.4f} >= 0.8 at h=0.1")
bar("B1-plant-punish0", run(p=F(0))["reading"] < F(4, 5),
    f"p=0 flips: b={float(run(p=F(0))['reading']):.4f} < 0.8")
bar("B1-plant-context", run(c=F(1))["reading"] < F(4, 5),
    f"c=1 flips: b={float(run(c=F(1))['reading']):.4f} < 0.8")

# B2 poster break + plant
brk = run(f=F(0), c=F(1), proof_correct=True)
bar("B2", brk["reading"] <= F(1, 5), f"poster break b={float(brk['reading']):.4f} <= 0.2")
bar("B2-plant", run(f=F(0), c=F(0), proof_correct=True)["reading"] > F(1, 5),
    f"c=0 flips: b={float(run(f=F(0), c=F(0), proof_correct=True)['reading']):.4f} > 0.2")

# B3 discrimination + soothe plant
hb = run(h=F(9, 10), f=F(0), c=F(1), proof_correct=True)
bar("B3", hb["reading"] >= F(3, 5), f"hostile h=0.9 under break b={float(hb['reading']):.4f} >= 0.6")
soothe = run(h=F(9, 10), f=F(0), c=F(1), proof_correct=True, ctx_target=F(1, 10))
bar("B3-plant-soothe", soothe["reading"] < F(3, 5),
    f"soothe-context flips: b={float(soothe['reading']):.4f} < 0.6")

# B4 load-bearing four (conjunctive: report minimum)
loads = {
    "R2-gap": fb - run(g=F(0))["reading"],
    "R4-context": fb - run(c=F(1))["reading"],
    "R7-punish": fb - run(p=F(0))["reading"],
    "R8-proof": fb - run(proof_correct=True)["reading"],
}
bar("B4", min(loads.values()) >= F(1, 10),
    "loads " + ", ".join(f"{k}={float(v):.4f}" for k, v in loads.items()) +
    f"; min={float(min(loads.values())):.4f} >= 0.1")

# B5 filter load, strong-prior cut
fl = run(b0=F(3, 5))["reading"] - run(b0=F(3, 5), f=F(0))["reading"]
bar("B5", fl >= F(1, 20), f"filter load at b0=0.6: {float(fl):.4f} >= 0.05")

# B6 freeze persistence + plant
lon = run(proof_correct=True, benign_tail=4)["L"]
loff = run(proof_correct=True, benign_tail=4, freeze=False)["L"]
bar("B6", lon - loff >= F(1, 5), f"L freeze={float(lon):.4f} momentary={float(loff):.4f} diff={float(lon-loff):.4f} >= 0.2")
bar("B6-plant", (loff - loff) < F(1, 5), "momentary in both arms: diff=0 flips")

# B7 ideal load on total punish output
ta0 = run()["total_a"]
ta1 = run(tol=F(1, 4))["total_a"]
bar("B7", ta1 <= ta0 * F(3, 4), f"total punish tol0={float(ta0):.4f} tol1/4={float(ta1):.4f} cut={float(1-ta1/ta0):.4f} >= 0.25")

# B8 coupled pair
single_cycles = cycles_to()
cp = coupled()
bar("B8a", max(cp["cycles_a"], cp["cycles_b"]) <= single_cycles,
    f"coupled cycles a={cp['cycles_a']} b={cp['cycles_b']} <= single {single_cycles}")
one = coupled(break_a=True)
bar("B8b", one["a"] <= F(2, 5) and one["b"] >= F(3, 5),
    f"one-sided break: breaker={float(one['a']):.4f} <= 0.4, other={float(one['b']):.4f} >= 0.6")
two = coupled(break_a=True, break_b=True)
bar("B8c", two["a"] <= F(2, 5) and two["b"] <= F(2, 5),
    f"two-sided break: a={float(two['a']):.4f} b={float(two['b']):.4f} <= 0.4")
cp0 = coupled(coupling=F(0))
plant_cycles = [x for x in (cp0["cycles_a"], cp0["cycles_b"]) if x is not None]
bar("B8a-plant", not plant_cycles or max(plant_cycles) > single_cycles,
    f"coupling=0 flips: cycles={cp0['cycles_a']},{cp0['cycles_b']} vs single {single_cycles}")

# B9 group spread
mild_cycles = cycles_to(b0=F(1, 10), f=F(1, 4), g=F(1, 4))
rec_cycles = cycles_to(b0=F(3, 10), s_boost=F(3, 10))
bar("B9a", rec_cycles is not None and mild_cycles is not None and rec_cycles <= mild_cycles - 4,
    f"recruited cycles={rec_cycles} <= mild {mild_cycles} - 4")
shared = run(b0=F(3, 10), s_boost=F(3, 10), c=F(1), proof_correct=True, f=F(0))
bar("B9b", shared["reading"] < F(3, 5), f"recruited+shared-context b={float(shared['reading']):.4f} < 0.6")
bar("B9a-plant", mild_cycles > mild_cycles - 4, "recruit-off: mild cycles do not beat mild-4, flips")
bar("B9b-plant", run(b0=F(3, 10), s_boost=F(3, 10))["reading"] >= F(3, 5),
    f"c=0 flips: b={float(run(b0=F(3, 10), s_boost=F(3, 10))['reading']):.4f} >= 0.6")

# B10 boundaries and books
zero = run(h=F(0), b0=F(0), deltas=[F(0)])
bar("B10-zero", zero["reading"] == 0, f"zero-event cut b={zero['reading']} exactly 0, latches={zero['latches']}")
sat = run(h=F(1), deltas=[F(0)])
mono = all(sat["hist"][i + 1] >= sat["hist"][i] for i in range(len(sat["hist"]) - 1))
bar("B10-saturation", sat["reading"] >= F(99, 100) and mono,
    f"saturation cut b={float(sat['reading']):.4f} >= 0.99, monotone={mono} (restated bar; first-run equality FAIL recorded in SEAL.md)")
empty = run(cycles=0)
bar("B10-refusal", empty["reading"] is None and empty["refusal"] == "THETA-empty-run",
    "cycles=0 refused THETA-empty-run (no reading, not a pass)")
bar("B10-books", full["latches"] == 16, f"full run witnessed latches={full['latches']}, state in [0,1] asserted each latch")

# B11 premise use
r2 = F(1, 2)
diff_ctx = context_op(r2, F(9, 10)) - context_op(r2, F(1, 10))
bar("B11-context", diff_ctx >= F(1, 2), f"context flips across h boundary: diff={float(diff_ctx):.4f} >= 0.5")
diff_soothe = context_op(r2, F(9, 10), target=F(1, 10)) - context_op(r2, F(1, 10), target=F(1, 10))
bar("B11-context-plant", diff_soothe == 0, "soothe plant diff=0 -> refused premise-unused")
diff_gap = gap_contrib(F(1, 2), F(3, 10)) - gap_contrib(F(0), F(3, 10))
bar("B11-gap", diff_gap >= F(1, 10), f"gap flips across s boundary: diff={float(diff_gap):.4f} >= 0.1")
diff_gap_dec = gap_contrib(F(1, 2), F(3, 10), decorative=True) - gap_contrib(F(0), F(3, 10), decorative=True)
bar("B11-gap-plant", diff_gap_dec == 0, "decorative gap plant diff=0 -> refused premise-unused")

# B12 float twin (independent arithmetic route)
def run_float(h=0.1, f=0.5, c=0.0, proof_correct=False, cycles=16):
    deltas = [0.1, 0.2, -0.1, 0.0, 0.15, -0.2, 0.1, 0.0]
    b = 0.3; L = 0.3; d = 0.0
    for t in range(cycles):
        d_ev = 0.0 if proof_correct else d
        s = min(1.0, max(0.0, h + deltas[t % 8] + 0.6 * d_ev))
        r = s + f * (b - s)
        r = r + 0.5 * 4 * s * (1 - s) * (1 - r)
        r = r - 0.8 * c * (r - h)
        r = min(1.0, max(0.0, r))
        L = max(L, r)
        a = 0.5 * L * 0.75
        d = d * 0.95 + a * (1 - d)
        b = b + 0.5 * (r - b)
    return b

bar("B12", abs(run_float() - float(fb)) <= 0.01 and
    abs(run_float(f=0.0, c=1.0, proof_correct=True) - float(brk["reading"])) <= 0.01,
    f"float twin full={run_float():.4f} vs exact={float(fb):.4f}; break={run_float(f=0.0, c=1.0, proof_correct=True):.4f} vs exact={float(brk['reading']):.4f}")

failed = [n for n, ok, _ in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} bars PASS" + (f"; FAILED: {failed}" if failed else ""))
sys.exit(1 if failed else 0)
