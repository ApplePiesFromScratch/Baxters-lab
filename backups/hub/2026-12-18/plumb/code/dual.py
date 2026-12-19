# independent exact check of the practice runs: dual numbers over Fractions, written without the repo's code
from fractions import Fraction as F
import sys
class D:
    def __init__(s, v, r): s.v, s.r = F(v), F(r)
    def __add__(s, o): return D(s.v + o.v, s.r + o.r)
    def __mul__(s, o): return D(s.v * o.v, s.r * o.v + s.v * o.r)
    def __truediv__(s, o):
        if o.v == 0: return None
        return D(s.v / o.v, (s.r * o.v - s.v * o.r) / (o.v * o.v))
x3 = D(3, 1); x2 = D(2, 1); one = D(1, 0)
lean = {"x/(x*x) at 3": (F(3, 9), F(-9, 81)), "x^3 at 2 rate": (None, F(12)), "1/(1/x) at 3": (F(3), F(1))}
mine = {"x/(x*x) at 3": x3 / (x3 * x3), "x^3 at 2 rate": x2 * x2 * x2, "1/(1/x) at 3": one / (one / x3)}
plant = "--plant" in sys.argv
if plant: lean["x/(x*x) at 3"] = (F(1, 3), F(-1, 8))
bad = 0
for k, (v, r) in lean.items():
    m = mine[k]; ok = (v is None or m.v == v) and m.r == r
    bad += not ok; print(f"{k:16s} lean {v},{r}  independent {m.v},{m.r}  {'agree' if ok else 'DIFFER'}")
print("practice:", "PASS" if not bad else f"FAIL ({bad})"); sys.exit(1 if bad else 0)
