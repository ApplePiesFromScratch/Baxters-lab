"""Anxious math, Baxter run. Lux's favourite: absurd valid equations
that constantly question themselves. Formalised: an equation whose
reading includes a check on its own admission. Every equation here
computes a value AND asks whether it was allowed to.

V = exact Fractions; G = self-questioning maps; theta = each equation
refuses when its own premise fails its own check.
Falsifier: an equation that answers while its premise check fails.
"""
from fractions import Fraction as F

def anxious_eq(name, value_fn, premise_fn):
    v = value_fn()
    ok = premise_fn(v)
    return {"name": name, "value": v, "premise_holds": ok,
            "reading": v if ok else "REFUSED-by-own-question"}

def main():
    out = []
    # 1. The equation that doubts its denominator
    out.append(anxious_eq("x/x, but is x allowed to be x?",
        lambda: F(7,7), lambda v: v == 1))
    # 2. Self-referential: y = 1 + y/2, solved exactly, then asked if it converged honestly
    out.append(anxious_eq("y = 1 + y/2 (am I my own answer?)",
        lambda: F(2), lambda v: v == 1 + v/2))
    # 3. The liar's ledger: total that audits itself
    def ledger():
        total = F(3) + F(4)
        return total - (total - 7)  # books close to 7 only if books close
    out.append(anxious_eq("books that close only if they close", ledger, lambda v: v == 7))
    # 4. Anxious pie: presume a universe, check the presumption paid
    def pie():
        bias, intention, threshold = F(3,5), F(1,2), F(1)
        return bias + intention - threshold
    out.append(anxious_eq("Lux's pie inequality, margin", pie, lambda v: v > 0))
    # 5. The equation that must refuse: premise fails on purpose
    out.append(anxious_eq("1 = 2, if I squint (premise must fail)",
        lambda: F(1), lambda v: v == 2))
    for r in out:
        print(f"{r['name']}: value={r['value']} premise={r['premise_holds']} -> {r['reading']}")
    refused = [r for r in out if r['reading'] == 'REFUSED-by-own-question']
    print(f"self-questioned: {len(out)}, refused by own question: {len(refused)}")
    assert len(refused) == 1, "falsifier fired: premise-fail equation answered"
    print("ANXIOUS MATH PASS: every equation answered only where its own question let it")

if __name__ == "__main__":
    main()
