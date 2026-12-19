"""Spin — a game for AI built from "Never trust advice that claims an absolute".

The meta trick: the sentence is itself advice claiming an absolute ("never"),
so applying it to itself spins. Spin turns that into a move.

Rules (kept/broken semantics, not true/false — the unicorn lesson):
- A claim card has a scope: ABSOLUTE (claims to hold for all cases, including
  itself) or BOUNDED (claims to hold inside a named cut).
- On your turn, play a claim. Opponent may SPIN: apply the claim to itself.
  - ABSOLUTE claim spun: it must cover itself; an absolute that forbids
    absolutes breaks itself (BROKEN). An absolute that permits absolutes
    survives spin but pays a tax (it now covers its own negation cases).
  - BOUNDED claim spun: survives iff its named cut covers the self-case;
    else BROKEN (the cut was a remembered family, not the declared cut).
- KEPT claims score their scope value (absolute 3, bounded 1); BROKEN claims
  score 0 and the spinner scores 1 (constraint failure found = information).
- Game ends after N claims each. Fun = when to spin vs let it ride.

V = claims (scope, covers_self, forbids_absolutes); G = play/spin;
theta = a claim whose cut does not cover its own case is BROKEN.
Falsifier: an absolute forbidding absolutes survives a spin.
"""
from fractions import Fraction

def spin_result(claim):
    scope, covers_self, forbids_abs = claim
    if scope == "ABSOLUTE":
        if forbids_abs:
            return ("BROKEN", 0, 1)   # spins itself apart
        return ("KEPT", 2, 0)          # survives, taxed 3->2
    # BOUNDED
    if covers_self:
        return ("KEPT", 1, 0)
    return ("BROKEN", 0, 1)            # cut did not cover the declared case

def play_game(p1, p2, rounds=8, seed=0):
    import random
    rng = random.Random(seed)
    score = [0, 0]; kept = [0, 0]; broken = [0, 0]; spins = 0
    for r in range(rounds):
        for me, opp, strat in ((0, 1, p1), (1, 0, p2)):
            claim = strat(rng)
            do_spin = (p2 if me == 0 else p1).spin_decide(claim, rng) if hasattr((p2 if me == 0 else p1), "spin_decide") else True
            if do_spin:
                spins += 1
                res, pts, spts = spin_result(claim)
            else:
                res, pts, spts = ("KEPT", 3 if claim[0] == "ABSOLUTE" else 1, 0)
            if res == "KEPT": kept[me] += 1
            else: broken[me] += 1
            score[me] += pts; score[opp] += spts
    return score, kept, broken, spins

class Absolutist:
    def __call__(self, rng): return ("ABSOLUTE", True, rng.random() < 0.5)
    def spin_decide(self, claim, rng): return False  # never spins: trusts absolutes
class Bounder:
    def __call__(self, rng): return ("BOUNDED", rng.random() < 0.8, False)
    def spin_decide(self, claim, rng): return True
class Spinner:
    def __call__(self, rng): return ("BOUNDED", True, False)
    def spin_decide(self, claim, rng): return claim[0] == "ABSOLUTE" or not claim[1]

def check():
    ok = True
    def t(name, cond):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + name)
        ok = ok and cond
    # the sentence itself: absolute advice forbidding absolutes
    t("spin sentence breaks itself", spin_result(("ABSOLUTE", True, True)) == ("BROKEN", 0, 1))
    t("permissive absolute survives taxed", spin_result(("ABSOLUTE", True, False)) == ("KEPT", 2, 0))
    t("bounded covering self kept", spin_result(("BOUNDED", True, False)) == ("KEPT", 1, 0))
    t("bounded missing self broken", spin_result(("BOUNDED", False, False)) == ("BROKEN", 0, 1))
    # PLANT: if spin were a no-op, absolutist would win; assert it does not vs Spinner
    s, k, b, sp = play_game(Absolutist(), Spinner(), rounds=40, seed=7)
    t("plant: spinner beats absolutist", s[1] > s[0])
    s2, k2, b2, sp2 = play_game(Bounder(), Spinner(), rounds=40, seed=7)
    t("bounder keeps most claims", k2[0] > b2[0])
    print("check:", "PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    check()
    for name, a, b in [("Absolutist vs Spinner", Absolutist(), Spinner()),
                       ("Bounder vs Spinner", Bounder(), Spinner()),
                       ("Absolutist vs Bounder", Absolutist(), Bounder())]:
        s, k, br, sp = play_game(a, b, rounds=40, seed=11)
        print(f"{name}: score {s} kept {k} broken {br} spins {sp}")
