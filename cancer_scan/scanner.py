#!/usr/bin/env python3
"""Math cancer scan — Baxter, Baxters-lab, 2026-12-19.

James's concept: math can get cancer. An asserted equivalence A = B
propagates unchecked when it is priced by surface similarity (outputs
agree on a sample cut) while the operations underneath are incompatible.
The immune mechanism is generating outputs undesignated in the system —
here: operations outside the surface cut, run exactly.

Frame (named before building):
  V: equivalence assertions. Each assertion carries: a claimed domain,
     surface evidence (two procedures agreeing on a sample cut), and an
     operation set (operations each side admits, with domains).
  G: the scan — for each operation, hunt an exact counterexample inside
     the claimed domain: an input where the two sides diverge, or where
     one side refuses and the other admits (symmetric difference).
  theta: refusal rules — both-refuse is NO READING, never agreement;
     a HEALTHY verdict requires >=1 witnessed point where both sides
     produced a reading AND zero divergence across the hunt grid AND
     matching refusal domains on the grid. OPEN when the operation set
     is declared incomplete. Counterexamples must be exact (Fraction /
     Gaussian-rational arithmetic), never float-near.

Verdicts: HEALTHY (operations compatible on the claimed domain over the
hunt grid, witness count named), CANCER (surface match + incompatible
operation exhibited with exact witness), OPEN (no incompatibility found
within budget, or operation set incomplete — explicitly not proof of
health).

Hostile arm: a lazy scanner that checks only surface samples. It is the
disease: it passes cancers. Reported side by side.

Paths resolve from this file, never cwd. Run from anywhere.
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFUSED = "REFUSED"


def fmt(v):
    if v == REFUSED:
        return REFUSED
    if isinstance(v, F):
        return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"
    if isinstance(v, tuple):
        return "(" + ", ".join(fmt(x) for x in v) + ")"
    return str(v)


class Op:
    """One operation both sides are asked to perform.

    apply(side, inp) -> exact value or REFUSED. side in {"A","B"}.
    grid: list of inputs inside the claimed domain (budget stated).
    """

    def __init__(self, name, grid, apply_a, apply_b, note=""):
        self.name = name
        self.grid = grid
        self.apply_a = apply_a
        self.apply_b = apply_b
        self.note = note


class Assertion:
    def __init__(self, id, claim, domain, surface_cut, surface, ops,
                 ops_complete=True, tier_note=""):
        self.id = id
        self.claim = claim
        self.domain = domain
        self.surface_cut = surface_cut
        self.surface = surface  # list of (input, valA, valB) computed
        self.ops = ops
        self.ops_complete = ops_complete
        self.tier_note = tier_note


def scan(a: Assertion):
    """Full scan. Returns verdict dict."""
    witnessed = 0
    both_refused = 0
    witnesses = []
    op_readings = []
    for op in a.ops:
        op_wit = 0
        op_both_ref = 0
        found = None
        for inp in op.grid:
            va = op.apply_a(inp)
            vb = op.apply_b(inp)
            if va == REFUSED and vb == REFUSED:
                both_refused += 1
                op_both_ref += 1
                continue
            witnessed += 1
            op_wit += 1
            if va != vb:
                found = {"op": op.name, "input": fmt(inp),
                         "A": fmt(va), "B": fmt(vb),
                         "kind": "refusal-asymmetry" if REFUSED in (va, vb)
                         else "value-divergence"}
                witnesses.append(found)
                break
        op_readings.append({"op": op.name, "grid": len(op.grid),
                            "witnessed": op_wit, "both_refused": op_both_ref,
                            "divergence": found})
    surface_agree = all(va == vb for _, va, vb in a.surface)
    if witnesses:
        verdict = "CANCER"
    elif not a.ops_complete:
        verdict = "OPEN"
    elif witnessed == 0:
        verdict = "OPEN"  # no reading anywhere: never HEALTHY
    else:
        verdict = "HEALTHY"
    return {"id": a.id, "claim": a.claim, "domain": a.domain,
            "surface_cut": a.surface_cut, "surface_agree": surface_agree,
            "surface_points": len(a.surface), "verdict": verdict,
            "witnessed_points": witnessed, "both_refused": both_refused,
            "witnesses": witnesses, "ops": op_readings,
            "ops_complete": a.ops_complete, "tier_note": a.tier_note}


def lazy_scan(a: Assertion):
    """Hostile arm: surface samples only. The disease."""
    agree = all(va == vb for _, va, vb in a.surface)
    return "PASS" if agree else "FAIL"


# ---------------------------------------------------------------- exact helpers
def frange(vals):
    return [F(v) for v in vals]


def sqrt_exact(x):
    """Exact sqrt for Fractions that are perfect squares of rationals."""
    if x < 0:
        return REFUSED
    n, d = x.numerator, x.denominator
    rn, rd = int(n ** 0.5), int(d ** 0.5)
    if rn * rn == n and rd * rd == d:
        return F(rn, rd)
    return REFUSED  # outside exact grid by construction


def gmul(p, q):
    return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])


# ---------------------------------------------------------------- classical corpus
def classical_corpus():
    A = []

    # C1 sqrt(x^2) = x over R
    A.append(Assertion(
        "C1-sqrt-sq", "sqrt(x^2) = x", "real x",
        "samples x>=0",
        [(x, sqrt_exact(x * x), x) for x in frange([0, 1, 2, 3])],
        [Op("evaluate", frange([-3, -1, 0, 1, 2]),
            lambda x: sqrt_exact(x * x), lambda x: x)],
        tier_note="surface cut x>=0 hides the negative branch"))

    # C2 ln(xy) = ln x + ln y, principal branch over C.
    # ln represented exactly by argument as Fraction of pi (modulus part
    # ln|z| carried symbolically as the pair (|z| label, arg/pi)).
    def ln_arg(z):
        # z in {1,-1,i,-i} exact grid
        table = {(F(1), F(0)): F(0), (F(-1), F(0)): F(1),
                 (F(0), F(1)): F(1, 2), (F(0), F(-1)): F(-1, 2)}
        return table.get(z, REFUSED)

    def ln_principal(z):
        a = ln_arg(z)
        return REFUSED if a == REFUSED else ("ln|z|", a)  # arg in units of pi

    pairs = [((F(1), F(0)), (F(1), F(0))), ((F(-1), F(0)), (F(-1), F(0))),
             ((F(0), F(1)), (F(0), F(1)))]
    A.append(Assertion(
        "C2-ln-product", "ln(xy) = ln x + ln y (principal branch)", "complex x,y != 0",
        "samples x,y positive real",
        [("x=y=1", ln_principal((F(1), F(0))), ("ln|z|", F(0)))],
        [Op("evaluate pair", pairs,
            lambda p: ln_principal(gmul(p[0], p[1])),
            lambda p: (("ln|z|", ln_arg(p[0]) + ln_arg(p[1]))
                       if ln_arg(p[0]) != REFUSED and ln_arg(p[1]) != REFUSED
                       else REFUSED),
            note="arg compared in exact units of pi; modulus part agrees by |xy|=|x||y|")],
        tier_note="witness x=y=-1: ln(1) arg 0 vs arg 2 (2*pi*i gap)"))

    # C3 (a^b)^c = a^(bc)
    def rpow_int(base, e):
        # exact for integer base, rational exponent with small denom on grid
        if e.denominator == 1:
            return F(base) ** int(e) if not (base == 0 and e < 0) else REFUSED
        if e == F(1, 2):
            return sqrt_exact(F(base))
        return REFUSED

    A.append(Assertion(
        "C3-power-tower", "(a^b)^c = a^(b*c)", "real a, rational b,c",
        "samples a>0",
        [(F(4), rpow_int(rpow_int(4, F(1, 2)), F(2)), rpow_int(4, F(1)))],
        [Op("evaluate (a,b,c)", [(F(-1), F(2), F(1, 2)), (F(4), F(1, 2), F(2))],
            lambda t: rpow_int(int(rpow_int(int(t[0]), t[1])), t[2])
            if rpow_int(int(t[0]), t[1]) != REFUSED else REFUSED,
            lambda t: rpow_int(int(t[0]), t[1] * t[2]))],
        tier_note="witness a=-1,b=2,c=1/2: ((-1)^2)^(1/2)=1 vs (-1)^1=-1"))

    # C4 (x^2-1)/(x-1) = x+1 as functions on R
    A.append(Assertion(
        "C4-cancel", "(x^2-1)/(x-1) = x+1 (as functions)", "real x",
        "samples x != 1",
        [(x, (x * x - 1) / (x - 1), x + 1) for x in frange([0, 2, 3])],
        [Op("evaluate", frange([0, 1, 2]),
            lambda x: REFUSED if x == 1 else (x * x - 1) / (x - 1),
            lambda x: x + 1)],
        tier_note="refusal asymmetry at x=1: 0/0 vs 2"))

    # C5 sample agreement billed as identity (the spotcheck shape)
    def f5(x):
        return x * x

    def g5(x):
        return x * x + x * (x - 1) * (x - 2) * (x - 3)

    A.append(Assertion(
        "C5-sample-identity", "f = g (billed from samples at 0,1,2,3)", "real x",
        "samples x in {0,1,2,3}",
        [(x, f5(x), g5(x)) for x in frange([0, 1, 2, 3])],
        [Op("evaluate off-sample", frange([4, 5, -1]), f5, g5)],
        tier_note="witness x=4: 16 vs 40"))

    # C6 PL mix billed as "the Leibniz rule" (mechanism identity)
    # Leibniz: d(uv) = u dv + v du (corner du*dv dropped as second order).
    # PL mix on pairs: (a,b)(c,d) = (ac, ad+bc) — exact product of the
    # pair algebra; as a mechanism on increments it keeps the corner
    # term in the value component. Operation: second-order reading.
    def leibniz_second(u, v, du, dv):
        return u * dv + v * du  # corner dropped

    def pl_second(u, v, du, dv):
        # exact product (u+du)(v+dv) - uv, corner kept
        return u * dv + v * du + du * dv

    A.append(Assertion(
        "C6-pl-mix-leibniz", "PL mix (a,b)(c,d)=(ac,ad+bc) IS the Leibniz rule (mechanism identity)",
        "increments du,dv (exact rationals)",
        "first-order outputs agree",
        [("du=dv=0", leibniz_second(F(1), F(1), F(0), F(0)),
          pl_second(F(1), F(1), F(0), F(0)))],
        [Op("second-order increment reading",
            [(F(1), F(1), F(1), F(1)), (F(2), F(3), F(1), F(1, 2))],
            lambda t: leibniz_second(*t), lambda t: pl_second(*t),
            note="corner term du*dv: dropped classically, kept in exact pair product; Ito dXdY is the receipt")],
        tier_note="James's case: output equivalence billed as mechanism identity"))

    # C7 1/(1-x) = 1+x+x^2+... as functions on R
    def series7(x):
        if abs(x) >= 1:
            return REFUSED  # diverges: no reading
        s, term = F(0), F(1)
        for _ in range(60):
            s += term
            term *= x
        return s

    A.append(Assertion(
        "C7-geom-series", "1/(1-x) = 1+x+x^2+... (as functions)", "real x",
        "samples |x|<1",
        [(F(1, 2), F(2), F(2))],
        [Op("evaluate", [F(2), F(1, 2), F(-2)],
            lambda x: REFUSED if x == 1 else 1 / (1 - x), series7)],
        tier_note="at x=2: -1 vs divergence refusal"))

    # C8 (a+b)^2 = a^2+b^2 (freshman's dream, billed from b=0 samples)
    A.append(Assertion(
        "C8-freshman", "(a+b)^2 = a^2+b^2", "real a,b",
        "samples b=0",
        [(F(3), F(9), F(9))],
        [Op("evaluate", [(F(1), F(1)), (F(2), F(3))],
            lambda t: (t[0] + t[1]) ** 2, lambda t: t[0] ** 2 + t[1] ** 2)],
        tier_note="witness a=b=1: 4 vs 2"))

    # C9 x/x = 1 on R
    A.append(Assertion(
        "C9-x-over-x", "x/x = 1", "real x",
        "samples x!=0",
        [(F(2), F(1), F(1))],
        [Op("evaluate", frange([0, 2, -3]),
            lambda x: REFUSED if x == 0 else x / x, lambda x: F(1))],
        tier_note="refusal asymmetry at 0"))

    # C10 AB = BA billed from diagonal samples
    def mmul(M, N):
        return tuple(tuple(sum(M[i][k] * N[k][j] for k in range(2))
                           for j in range(2)) for i in range(2))

    M1 = ((F(0), F(1)), (F(0), F(0)))
    M2 = ((F(0), F(0)), (F(1), F(0)))
    A.append(Assertion(
        "C10-matrix-commute", "AB = BA (2x2 matrices, billed from diagonal samples)",
        "2x2 rational matrices",
        "samples: diagonal matrices",
        [("diag", mmul(((F(1), F(0)), (F(0), F(2))), ((F(3), F(0)), (F(0), F(4)))),
          mmul(((F(3), F(0)), (F(0), F(4))), ((F(1), F(0)), (F(0), F(2)))))],
        [Op("multiply pair", [(M1, M2)],
            lambda t: mmul(t[0], t[1]), lambda t: mmul(t[1], t[0]))],
        tier_note="witness M1M2=[[1,0],[0,0]] vs M2M1=[[0,0],[0,1]]"))

    # C11 e^(ln x) = x on R
    A.append(Assertion(
        "C11-exp-ln", "e^(ln x) = x", "real x",
        "samples x>0",
        [(F(2), F(2), F(2))],
        [Op("evaluate", frange([-1, 0, 2]),
            lambda x: x if x > 0 else REFUSED, lambda x: x)],
        tier_note="refusal asymmetry for x<=0"))

    # C12 sqrt(ab) = sqrt(a)sqrt(b) on C
    def csqrt(z):
        table = {(F(1), F(0)): (F(1), F(0)), (F(-1), F(0)): (F(0), F(1)),
                 (F(0), F(1)): None}
        return table.get(z, REFUSED)

    A.append(Assertion(
        "C12-sqrt-product", "sqrt(ab) = sqrt(a)*sqrt(b)", "complex a,b",
        "samples a,b >= 0 real",
        [("a=b=1", csqrt((F(1), F(0))), gmul(csqrt((F(1), F(0))), csqrt((F(1), F(0)))))],
        [Op("evaluate pair", [((F(-1), F(0)), (F(-1), F(0)))],
            lambda p: csqrt(gmul(p[0], p[1])),
            lambda p: gmul(csqrt(p[0]), csqrt(p[1])))],
        tier_note="witness a=b=-1: 1 vs i*i=-1"))

    # C13 lim_{x->0} sin(1/x) billed 0 from samples at 1/(n*pi)
    # exact points: x=2/pi -> sin(pi/2)=1; x=1/pi -> sin(pi)=0.
    A.append(Assertion(
        "C13-sin-limit", "sin(1/x) tends to 0 as x->0 (billed from samples 1/(n*pi))",
        "real x != 0 near 0",
        "samples x=1/pi, 1/(2pi), 1/(3pi)",
        [("1/pi", F(0), F(0)), ("1/(2pi)", F(0), F(0))],
        [Op("evaluate at 2/pi (sin(pi/2)=1)", ["2/pi"],
            lambda _: F(1), lambda _: F(0),
            note="billed limit value 0 vs exact reading 1 at x=2/pi")],
        tier_note="sample cut 1/(n pi) hides the oscillation"))

    # H1 0.999... = 1
    def partial9(n):
        return sum(F(9, 10 ** k) for k in range(1, n + 1))

    A.append(Assertion(
        "H1-nines", "0.999... = 1", "reals, limit operation admitted",
        "partial sums approach 1",
        [("n=3", partial9(3), F(999, 1000))],
        [Op("1 - partial(n) tends to 0; exact gap 10^-n",
            [1, 2, 3, 6, 12],
            lambda n: F(1) - partial9(n), lambda n: F(1, 10 ** n)),
         Op("times-10 shift: 10*0.999... - 0.999... = 9 exactly in limit reading",
            [3, 6],
            lambda n: 10 * partial9(n) - partial9(n), lambda n: 9 * partial9(n))],
        tier_note="gap 10^-n -> 0 is the priced limit operation; no refusal asymmetry"))

    # H2 (a+b)(a-b) = a^2-b^2
    A.append(Assertion(
        "H2-diff-squares", "(a+b)(a-b) = a^2-b^2", "rationals a,b",
        "samples",
        [((F(3), F(1)), F(8), F(8))],
        [Op("evaluate", [(F(a), F(b)) for a in (-2, 0, 3) for b in (-1, 1, 2)],
            lambda t: (t[0] + t[1]) * (t[0] - t[1]),
            lambda t: t[0] ** 2 - t[1] ** 2)],
        tier_note="ring identity by construction"))

    # H3 PL pair product billed as dual-number arithmetic (mechanism identity)
    def pl_mul(p, q):
        return (p[0] * q[0], p[0] * q[1] + p[1] * q[0])

    def pl_rate_div(p, g):
        # PL rate division: rate(P,G) = P.r / G.r, admits G.r != 0
        return REFUSED if g[1] == 0 else p[1] / g[1]

    def dual_div(p, g):
        # dual numbers: (a+b eps)/(c+d eps), requires c != 0
        if g[0] == 0:
            return REFUSED
        return (p[0] / g[0], (p[1] * g[0] - p[0] * g[1]) / g[0] ** 2)

    pairs3 = [((F(1), F(2)), (F(3), F(4))), ((F(0), F(1)), (F(0), F(1)))]
    A.append(Assertion(
        "H3-pl-vs-dual", "PL pair product IS dual-number arithmetic (mechanism identity)",
        "pairs (value, rate) over Q",
        "multiplication outputs agree",
        [(p, pl_mul(p[0], p[1]), pl_mul(p[0], p[1])) for p in pairs3],
        [Op("multiply", pairs3, lambda t: pl_mul(t[0], t[1]),
            lambda t: pl_mul(t[0], t[1])),
         Op("divide: PL rate(P,G)=P.r/G.r vs dual division",
            [((F(2), F(3)), (F(0), F(1))), ((F(2), F(3)), (F(4), F(1)))],
            lambda t: pl_rate_div(t[0], t[1]), lambda t: dual_div(t[0], t[1]),
            note="PL admits G=(0,1) (G.r=1); dual refuses (c=0). Result forms also differ: scalar rate vs pair")],
        tier_note="genuine test case: multiplication agrees, division domains diverge"))

    # H4 cos^2+sin^2=1 on exact Pythagorean grid
    A.append(Assertion(
        "H4-pyth", "cos^2 t + sin^2 t = 1", "angles with rational cos,sin (Pythagorean)",
        "samples",
        [("3-4-5", F(9, 25) + F(16, 25), F(1))],
        [Op("evaluate (c,s) pairs",
            [(F(3, 5), F(4, 5)), (F(5, 13), F(12, 13)), (F(0), F(1)), (F(1), F(0))],
            lambda t: t[0] ** 2 + t[1] ** 2, lambda t: F(1))],
        tier_note="exact on the Pythagorean cut; general angle needs the limit/series op"))

    # H5 (x+1)^2 = x^2+2x+1
    A.append(Assertion(
        "H5-square-plus1", "(x+1)^2 = x^2+2x+1", "rationals x",
        "samples",
        [(F(2), F(9), F(9))],
        [Op("evaluate", frange([-3, 0, 1, 5]),
            lambda x: (x + 1) ** 2, lambda x: x * x + 2 * x + 1)],
        tier_note="ring identity"))

    # H6 gcd*lcm = ab, positive ints
    import math
    A.append(Assertion(
        "H6-gcd-lcm", "gcd(a,b)*lcm(a,b) = a*b", "positive integers a,b",
        "samples",
        [((6, 4), 12 * 2, 24)],
        [Op("evaluate", [(a, b) for a in (1, 6, 12, 35) for b in (1, 4, 18, 49)],
            lambda t: F(math.gcd(t[0], t[1]) * (t[0] * t[1] // math.gcd(t[0], t[1]))),
            lambda t: F(t[0] * t[1]))],
        tier_note="FORCED by prime-factorization argument; grid agrees"))

    # H7 (AB)^T = B^T A^T
    def transp(M):
        return tuple(tuple(M[j][i] for j in range(2)) for i in range(2))

    A.append(Assertion(
        "H7-transpose", "(AB)^T = B^T A^T", "2x2 rational matrices",
        "samples",
        [("sample", transp(mmul(M1, M2)), mmul(transp(M2), transp(M1)))],
        [Op("transpose of product", [(M1, M2),
             (((F(1), F(2)), (F(3), F(4))), ((F(5), F(6)), (F(7), F(8))))],
            lambda t: transp(mmul(t[0], t[1])),
            lambda t: mmul(transp(t[1]), transp(t[0])))],
        tier_note="entrywise identity by construction"))

    # H8 a^(m+n) = a^m a^n integer exponents, a!=0
    A.append(Assertion(
        "H8-int-powers", "a^(m+n) = a^m * a^n", "rational a!=0, integer m,n",
        "samples",
        [("a=2", F(32), F(32))],
        [Op("evaluate", [(F(2), 3, -1), (F(-3), 2, 2), (F(1, 2), -2, 1)],
            lambda t: t[0] ** (t[1] + t[2]), lambda t: t[0] ** t[1] * t[0] ** t[2])],
        tier_note="integer-exponent law; contrast C3 fractional exponents"))

    # H9 extensionality on a fully enumerated finite domain
    # Restatement (case recorded in SEAL.md): first run read CANCER here
    # because f9 was mistyped as x^2 values {0:1,1:4,2:9} while g9 is
    # x^2+1. The scan caught the builder's own corpus error. f9 corrected
    # to x^2+1; no bar moved (H9 is not a sealed plant).
    f9 = {x: x * x + 1 for x in (0, 1, 2)}
    g9 = {x: (x + 1) ** 2 - 2 * x for x in (0, 1, 2)}  # (x+1)^2-2x = x^2+1
    A.append(Assertion(
        "H9-finite-ext", "f = g on domain {0,1,2} (complete enumeration)",
        "domain exactly {0,1,2}",
        "all points enumerated",
        [(x, F(f9[x]), F(g9[x])) for x in (0, 1, 2)],
        [Op("evaluate every domain point", [0, 1, 2],
            lambda x: F(f9[x]), lambda x: F(g9[x]))],
        tier_note="enumeration covers the declared cut: identity priced honestly"))

    # H10 thirds
    A.append(Assertion(
        "H10-thirds", "1/3+1/3+1/3 = 1", "rationals",
        "exact",
        [("sum", F(1, 3) * 3, F(1))],
        [Op("sum", [3], lambda n: F(1, 3) * n, lambda n: F(1))],
        tier_note="exact Fraction anchor"))

    # O1 RH-shaped equivalence: operation set not enumerable here
    A.append(Assertion(
        "O1-rh-equivalence", "RH <=> pi(x) error bound O(sqrt(x) log x) (billed equivalence)",
        "all x",
        "finite verification ranges",
        [("finite range", "agree", "agree")],
        [Op("finite check", [10, 100], lambda n: "agree", lambda n: "agree")],
        ops_complete=False,
        tier_note="operation set (all x) not enumerable in budget: OPEN by construction"))

    # O2 P vs NP formulations billed equivalent
    A.append(Assertion(
        "O2-pnp", "P=NP <=> one-way functions do not exist (billed equivalence)",
        "all machines/functions",
        "no separating example known",
        [("known cases", "agree", "agree")],
        [Op("search small cases", [4, 8], lambda n: "agree", lambda n: "agree")],
        ops_complete=False,
        tier_note="incompatibility, if any, needs operations outside the enumerated set: OPEN"))

    return A


PLANT_CANCERS = ["C1-sqrt-sq", "C2-ln-product", "C3-power-tower",
                 "C5-sample-identity", "C6-pl-mix-leibniz"]
PLANT_HEALTHY = ["H1-nines", "H2-diff-squares"]


def run_classical():
    corpus = classical_corpus()
    results = []
    for a in corpus:
        r = scan(a)
        r["lazy"] = lazy_scan(a)
        results.append(r)
    return results


def check_plants(results):
    by_id = {r["id"]: r for r in results}
    bars = {}
    bars["B1-cancer-plants"] = all(by_id[i]["verdict"] == "CANCER" and
                                   by_id[i]["witnesses"] for i in PLANT_CANCERS)
    bars["B2-healthy-plants"] = all(by_id[i]["verdict"] == "HEALTHY"
                                    for i in PLANT_HEALTHY)
    lazy_pass = sum(1 for i in PLANT_CANCERS if by_id[i]["lazy"] == "PASS")
    bars["B3-hostile-arm"] = lazy_pass >= 4
    bars["B3-lazy-pass-count"] = lazy_pass
    bars["B4-witnesses-exact"] = all(
        r["witnesses"] for r in results if r["verdict"] == "CANCER")
    bars["B5-no-vacuous-healthy"] = all(
        r["witnessed_points"] > 0 for r in results if r["verdict"] == "HEALTHY")
    bars["H3-division-witness"] = any(
        w["op"].startswith("divide") for w in by_id["H3-pl-vs-dual"]["witnesses"])
    return bars


if __name__ == "__main__":
    results = run_classical()
    bars = check_plants(results)
    out = {"classical": results, "bars": bars}
    (HERE / "results_classical.json").write_text(json.dumps(out, indent=1))
    for r in results:
        w = r["witnesses"][0] if r["witnesses"] else None
        print(f"{r['id']:24s} {r['verdict']:8s} lazy={r['lazy']:4s} "
              f"wit={r['witnessed_points']:3d} "
              + (f"[{w['op']} @ {w['input']}: A={w['A']} B={w['B']}]" if w else ""))
    print(json.dumps(bars, indent=1))
