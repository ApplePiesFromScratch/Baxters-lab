"""Anxious math v2 — Lux's toy, rebuilt under the iffuse lesson.

Lux's favourite: absurd valid equations that constantly question
themselves. v1 (anxious_math.py) let each equation ask its question
of the value it had just produced — the premise read the output, so
the anxiety was decorative. Claude's iffuse finding, wearing a party
hat: a premise that is never used links nothing.

v2 formalisation. An anxious equation is a triple:
  inputs  — declared, exact Fractions (the cut the question reads)
  value   — computed from inputs
  premise — a check that reads the INPUTS (and, where stated, an
            independent second route), never only the value.
theta: the equation REFUSES when (a) its premise fails on the inputs,
or (b) its premise is UNUSED — perturbing a premise-relevant input
across the premise boundary does not move the reading. Decorative
anxiety is refused as anxiety.

SEALED BARS (written before the run; bars do not move):
B1  Every honest equation below answers exactly when its premise
    holds on the inputs, and refuses when it does not.
B2  Plants flip: (a) x=0 refuses x/x; (b) a cached-total ledger is
    caught by the independent recompute; (c) a decorative premise
    (ignores its input) is caught as PREMISE-UNUSED; (d) the liar
    equation refuses NO-FIXED-POINT; (e) raising the pie threshold
    past the margin flips the pie reading to REFUSED.
B3  Premise-use: for each honest equation, a perturbation that
    crosses its premise boundary flips its reading (premise used,
    iffuse-style). The fixed-point equation's value is confirmed by
    a second route (exact iteration) agreeing with the algebra.

V = exact Fractions over declared inputs; G = value/premise maps
above; theta = refuse on premise-fail or premise-unused.
Falsifier: an equation that answers while its premise fails on the
inputs, or whose reading survives its premise boundary crossing.
"""
from fractions import Fraction as F


class AnxiousEq:
    def __init__(self, name, inputs, value_fn, premise_fn, boundary_perturb):
        self.name = name
        self.inputs = inputs                # dict of Fractions / lists
        self.value_fn = value_fn            # inputs -> Fraction
        self.premise_fn = premise_fn        # inputs -> bool (reads inputs)
        self.boundary_perturb = boundary_perturb  # inputs -> inputs' crossing the boundary

    def read(self, inputs=None):
        inp = self.inputs if inputs is None else inputs
        if not self.premise_fn(inp):
            return ("REFUSED-premise-fails", None)
        return ("ANSWERED", self.value_fn(inp))

    def premise_used(self):
        # Premise-use is a STATUS flip across the premise boundary.
        # The value may legitimately move with inputs; what must move
        # is whether the equation is allowed to answer at all.
        base = self.read()[0]
        crossed = self.read(self.boundary_perturb(self.inputs))[0]
        return base != crossed


def eq_xx():
    # x/x, but is x allowed to be x? Premise reads the INPUT x.
    return AnxiousEq(
        "x/x, but is x allowed to be x?",
        {"x": F(7)},
        lambda i: i["x"] / i["x"],
        lambda i: i["x"] != 0,
        lambda i: {"x": F(0)},
    )


def eq_fixed_point():
    # y = 1 + y/2. Algebra says 2. Premise: exact iteration (second
    # route) converges to the algebraic value within the declared
    # tolerance of zero after enough steps — checked on the map,
    # not on the answer's say-so.
    def iterate(i, steps=60):
        y = F(0)
        for _ in range(steps):
            y = i["a"] + y / i["b"]
        return y

    def premise(i):
        # contraction premise on inputs: |1/b| < 1, and the iterated
        # route lands within 1e-12 of the closed form a/(1-1/b).
        if abs(i["b"]) <= 1:
            return False
        closed = i["a"] / (1 - F(1, 1) / i["b"])
        return abs(iterate(i) - closed) < F(1, 10**12)

    return AnxiousEq(
        "y = a + y/b (am I my own answer?)",
        {"a": F(1), "b": F(2)},
        lambda i: i["a"] / (1 - F(1, 1) / i["b"]),
        premise,
        lambda i: {"a": F(1), "b": F(1)},   # b=1: no contraction, premise dies
    )


def eq_ledger():
    # Books that close only if they close. Premise: an independent
    # recompute from the entries agrees with the declared total.
    return AnxiousEq(
        "books that close only if they close",
        {"entries": [F(3), F(4), F(-2)], "declared_total": F(5)},
        lambda i: i["declared_total"],
        lambda i: sum(i["entries"], F(0)) == i["declared_total"],
        lambda i: {"entries": i["entries"], "declared_total": F(6)},
    )


def eq_pie():
    # Lux's pie inequality: Universe != Pie Substrate unless
    # (Bias Alignment + Symbiotic Intention) > Entropic Threshold.
    # Premise reads the three inputs; the margin is the value.
    return AnxiousEq(
        "Lux's pie inequality (margin)",
        {"bias": F(3, 5), "intention": F(1, 2), "threshold": F(1)},
        lambda i: i["bias"] + i["intention"] - i["threshold"],
        lambda i: i["bias"] + i["intention"] > i["threshold"],
        lambda i: {"bias": i["bias"], "intention": i["intention"], "threshold": F(2)},
    )


def eq_liar():
    # "This reading is refused." Value: 1 if answered. Premise: the
    # reading is consistent — answered iff not refused. No fixed
    # point exists; the honest move is refusal naming the mode.
    def premise(i):
        answered = True
        # consistency demands answered == (not refused) and the
        # equation asserts refused == answered: unsatisfiable.
        return answered != answered  # always False: NO-FIXED-POINT

    return AnxiousEq(
        "this reading is refused (liar's latch)",
        {"asserts_refusal": F(1)},
        lambda i: F(1),
        premise,
        lambda i: {"asserts_refusal": F(0)},
    )


def eq_decorative():
    # PLANT (c): premise ignores its inputs entirely — v1's disease,
    # pie-shaped so the value stays defined across the boundary.
    return AnxiousEq(
        "PLANT decorative premise (always fine, trust me)",
        {"bias": F(3, 5), "intention": F(1, 2), "threshold": F(1)},
        lambda i: i["bias"] + i["intention"] - i["threshold"],
        lambda i: True,
        lambda i: {"bias": i["bias"], "intention": i["intention"], "threshold": F(2)},
    )


def eq_cached_ledger():
    # PLANT (b): value served from a stale cache; premise recomputes.
    return AnxiousEq(
        "PLANT cached-total ledger (entries moved, total didn't)",
        {"entries": [F(3), F(4), F(1)], "declared_total": F(5)},
        lambda i: i["declared_total"],
        lambda i: sum(i["entries"], F(0)) == i["declared_total"],
        lambda i: {"entries": i["entries"], "declared_total": F(8)},
    )


HONEST = [eq_xx, eq_fixed_point, eq_ledger, eq_pie]
PLANTS = [eq_liar, eq_decorative, eq_cached_ledger]


def main():
    rows = []
    for make in HONEST + PLANTS:
        eq = make()
        status, val = eq.read()
        used = eq.premise_used()
        verdict = status
        if status == "ANSWERED" and not used:
            verdict = "REFUSED-premise-unused"
        if eq.name.startswith("this reading"):
            verdict = "REFUSED-no-fixed-point" if status != "ANSWERED" else "ANSWERED?!"

        rows.append((eq.name, status, val, used, verdict))
        print(f"{eq.name}\n  read={status} value={val} premise_used={used} -> {verdict}")
    return rows


if __name__ == "__main__":
    main()
