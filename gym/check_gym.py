#!/usr/bin/env python3
"""check_gym.py — gym house check with plants.

Every metric must move when its plant is loaded, or the equipment is
lying (RIGOR 3). Paths __file__-relative.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sign_ladder, coverage_press, anchor_deadlift, endurance

def main():
    ok = True
    c1 = sign_ladder.plant_caught()
    print(f"{'PASS' if c1 else 'FAIL'} G1 sign plant (cofactor flip) caught by route disagreement")
    ok &= c1
    done, errs = sign_ladder.run_level(3, 5)
    c2 = errs == 0 and done > 0
    print(f"{'PASS' if c2 else 'FAIL'} G2 sign ladder clean level: {done} systems, {errs} errors")
    ok &= c2
    c3 = coverage_press.min_budget(50, coverage_press.probes_floor) < coverage_press.min_budget(50, coverage_press.probes_naive)
    print(f"{'PASS' if c3 else 'FAIL'} G3 coverage floor beats naive at depth 50")
    ok &= c3
    c3p = coverage_press.witness_of(50) not in coverage_press.probes_naive(50, 10)
    print(f"{'PASS' if c3p else 'FAIL'} G3-plant starved schedule misses witness (equipment can fail)")
    ok &= c3p
    truth = anchor_deadlift.parse(anchor_deadlift.bill("equiv_graph_reading"))
    clean = anchor_deadlift.bill("equiv_graph_reading")
    c4 = anchor_deadlift.audit(clean, truth)
    print(f"{'PASS' if c4 else 'FAIL'} G4 clean bill passes anchor audit")
    ok &= c4
    c4p = not anchor_deadlift.audit(anchor_deadlift.doctor(1, clean, truth), truth)
    print(f"{'PASS' if c4p else 'FAIL'} G4-plant digit-doctored bill caught")
    ok &= c4p
    from fractions import Fraction
    o_fine, _ = endurance.settle(200, 1024)
    o_coarse, _ = endurance.settle(200, 8)
    c5 = abs(o_coarse - Fraction(941, 128)) > abs(o_fine - Fraction(941, 128))
    print(f"{'PASS' if c5 else 'FAIL'} G5 endurance plant: coarse grain drifts more")
    ok &= c5
    print("check_gym:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
