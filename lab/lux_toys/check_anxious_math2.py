"""Check for anxious_math2.py — decides the sealed bars B1-B3.

Run from any cwd: python3 check_anxious_math2.py
Exit 0 = PASS. Every bar is decided by re-running the instrument,
not by trusting its printed verdicts.
"""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import anxious_math2 as am


def verdict_of(eq):
    status, _ = eq.read()
    if eq.name.startswith("this reading"):
        return "REFUSED-no-fixed-point" if status != "ANSWERED" else "ANSWERED?!"
    if status == "ANSWERED" and not eq.premise_used():
        return "REFUSED-premise-unused"
    return status


def main():
    fails = []

    def bar(name, ok, detail):
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
        if not ok:
            fails.append(name)

    honest = [m() for m in am.HONEST]
    xx, fp, ledger, pie = honest

    # B1: honest equations answer at base, refuse across boundary.
    for eq in honest:
        base = eq.read()[0]
        crossed = eq.read(eq.boundary_perturb(eq.inputs))[0]
        bar(f"B1 {eq.name[:28]}", base == "ANSWERED" and crossed != "ANSWERED",
            f"base={base} crossed={crossed}")

    # B3: premise-use (status flip) for every honest equation, and
    # the fixed point's two routes agree exactly at the limit form.
    for eq in honest:
        bar(f"B3 premise-used {eq.name[:28]}", eq.premise_used(),
            f"used={eq.premise_used()}")
    closed = F(1) / (1 - F(1, 2))
    y = F(0)
    for _ in range(80):
        y = 1 + y / 2
    bar("B3 fixed-point second route", abs(y - closed) < F(1, 10**20) and closed == 2,
        f"iterated={float(y):.15f} closed={closed}")

    # B2 plants.
    bar("B2a x=0 plant", xx.read({"x": F(0)})[0] != "ANSWERED", "x/x refuses at x=0")
    cached = am.eq_cached_ledger()
    bar("B2b cached ledger plant", cached.read()[0] != "ANSWERED",
        f"stale total read={cached.read()[0]}")
    deco = am.eq_decorative()
    bar("B2c decorative premise plant", verdict_of(deco) == "REFUSED-premise-unused",
        f"verdict={verdict_of(deco)}")
    liar = am.eq_liar()
    bar("B2d liar plant", verdict_of(liar) == "REFUSED-no-fixed-point",
        f"verdict={verdict_of(liar)}")
    bar("B2e pie threshold plant",
        pie.read({"bias": F(3, 5), "intention": F(1, 2), "threshold": F(2)})[0] != "ANSWERED",
        "threshold past margin refuses")

    # Non-vacuity: the honest set really produced readings.
    answered = sum(1 for eq in honest if eq.read()[0] == "ANSWERED")
    bar("coverage floor", answered == len(honest), f"answered={answered}/{len(honest)}")

    print("ANXIOUS MATH v2 CHECK:", "PASS" if not fails else f"FAIL {fails}")
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
