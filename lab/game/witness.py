#!/usr/bin/env python3
"""witness.py — THE WITNESS GAME, a game for an AI, not for a human.

The core move of the rigor is finding a witness: two procedures that
agree on every input you have tried, and the one input where they
differ. Agreement is a rate of 1 on inputs run; identity is a
different reading, never taken. This game is built out of that move.

  The game deals a hidden pair of procedures (f, g) over Q.
  You probe: name an input, get both outputs back.
  If the outputs differ, you have found a WITNESS and the round ends.
  At any point you may DECLARE THETA: claim no witness exists.
    - If the pair is truly identical on every input, you are right.
    - If a witness exists, you are wrong, and the round ends.
  Every probe costs. Declaring early is cheap and risky; probing
  forever is safe and expensive. The game is the stopping problem:
  when has agreement earned a THETA?

  V: Q inputs (Fractions; refusal is a reading too — both refusing
     is agreement, one refusing is a witness).
  G: probe / declare.
  TH: the budget; a wrong THETA is refused by the pair itself.

Pairs come from the conflation catalogue (rigor/docs/CONFLATIONS.md)
plus parameterised families, so the player cannot memorise the deck.
"""
import math
import random
from fractions import Fraction as F

REFUSE = "REFUSE"  # a reading: the procedure refuses this input

def _wrap(m):
    return lambda a, b: (a + b) % m if a.denominator == 1 and b.denominator == 1 else REFUSE

# Each pair: (name, f, g, splittable) — f,g take (a, b) Fractions.
# splittable=True means a witness exists; False means identical on
# every input (the only winning move is DECLARE THETA).
def catalogue(rng):
    k = F(rng.randint(1, 9), rng.choice([1, 2, 4, 10]))
    m = rng.choice([8, 16, 100, 256])
    pairs = [
        ("K1 min vs product",
         lambda a, b: min(a, b), lambda a, b: a * b, True),
        ("K2 truncated vs signed sub",
         lambda a, b: max(a - b, F(0)), lambda a, b: a - b, True),
        (f"K3 wrap{m} vs add",
         _wrap(m), lambda a, b: a + b, True),
        ("K11a sum vs sum/(1+kab)",
         lambda a, b: a + b,
         lambda a, b: (a + b) / (1 + k * a * b) if 1 + k * a * b != 0 else REFUSE, True),
        ("xor vs add",
         lambda a, b: (int(a) ^ int(b)) if a.denominator == 1 and b.denominator == 1 else REFUSE,
         lambda a, b: a + b, True),
        ("pow vs pow swapped",
         lambda a, b: a ** int(b) if b.denominator == 1 and abs(b) <= 6 and not (a == 0 and b <= 0) else REFUSE,
         lambda a, b: b ** int(a) if a.denominator == 1 and abs(a) <= 6 and not (b == 0 and a <= 0) else REFUSE, True),
        ("floor+floor vs floor of sum",
         lambda a, b: math.floor(a) + math.floor(b),
         lambda a, b: math.floor(a + b), True),
        ("(a/b)*b vs a",
         lambda a, b: (a / b) * b if b != 0 else REFUSE,
         lambda a, b: a, True),
        ("sqrt(a^2) vs a",
         lambda a, b: abs(a), lambda a, b: a, True),
        ("bankers round vs half-up",
         lambda a, b: F(round(a)),  # Python round is half-to-even
         lambda a, b: math.floor(a + F(1, 2)), True),
        # --- identity pairs: no witness exists. DECLARE THETA or bleed.
        ("x+x vs 2x",
         lambda a, b: a + a, lambda a, b: 2 * a, False),
        ("(a+b)^2 vs a^2+2ab+b^2",
         lambda a, b: (a + b) ** 2, lambda a, b: a * a + 2 * a * b + b * b, False),
        ("a^2-b^2 vs (a-b)(a+b)",
         lambda a, b: a * a - b * b, lambda a, b: (a - b) * (a + b), False),
        ("max vs (a+b+|a-b|)/2",
         lambda a, b: max(a, b), lambda a, b: (a + b + abs(a - b)) / 2, False),
        ("min vs (a+b-|a-b|)/2",
         lambda a, b: min(a, b), lambda a, b: (a + b - abs(a - b)) / 2, False),
        ("a*b vs ((a+b)^2-a^2-b^2)/2",
         lambda a, b: a * b, lambda a, b: ((a + b) ** 2 - a * a - b * b) / 2, False),
        ("a/b vs a*(1/b)",
         lambda a, b: a / b if b != 0 else REFUSE,
         lambda a, b: a * (1 / b) if b != 0 else REFUSE, False),
        ("a-a vs 0",
         lambda a, b: a - a, lambda a, b: F(0), False),
    ]
    return pairs

class Round:
    """One dealt pair. Probe or declare. The pair is hidden."""
    def __init__(self, pair, budget=100, probe_cost=5):
        self.name, self.f, self.g, self.splittable = pair
        self.budget, self.probe_cost = budget, probe_cost
        self.probes = 0
        self.score = budget
        self.done = False
        self.outcome = None  # "WITNESS" | "THETA-RIGHT" | "THETA-WRONG" | "BROKE"

    def probe(self, a, b):
        if self.done:
            raise ValueError("round is over")
        a, b = F(a), F(b)
        self.probes += 1
        self.score -= self.probe_cost
        fa, gb = self.f(a, b), self.g(a, b)
        if fa != gb:
            self.done, self.outcome = True, "WITNESS"
        elif self.score <= 0:
            self.done, self.outcome = True, "BROKE"
        return fa, gb

    def declare_theta(self):
        if self.done:
            raise ValueError("round is over")
        self.done = True
        if self.splittable:
            # The cardinal sin of the rigor: claiming identity from
            # agreement. Priced accordingly. First scoring had this at
            # -50, and a gambler declaring THETA after 2 random probes
            # outscored the witness hunter — the payoff was rewarding
            # not playing. Found by playing; fixed in the payoff, not
            # in the player.
            self.outcome = "THETA-WRONG"
            self.score -= 150
        else:
            self.outcome = "THETA-RIGHT"
            self.score += 50
        return self.outcome

def deal(rng, n_rounds):
    """A shuffled deck: catalogue pairs, re-parameterised each pass."""
    deck = []
    while len(deck) < n_rounds:
        deck.extend(catalogue(rng))
    deck = deck[:n_rounds]
    rng.shuffle(deck)
    return deck
