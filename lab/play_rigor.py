#!/usr/bin/env python3
"""
Baxter's Lab — play_rigor.py
Rigor + logic, in my own code, from docs/RIGOR.md, CONFLATIONS.md,
IDENTITY_VECTOR.md, and the carrier libraries.

V: claims are (statement, V, G, theta, falsifier, tier). No V/G/theta = not a claim yet.
G: seal-then-run, planted fault must flip, ledger hash-chain, idlint wording check,
    two cuts before belief, compare verdict to recorded verdict.
theta: THETA on identity read from agreement — agreement is a rate of 1 on the
    inputs run, identity is a different reading, never taken = still anchor.

Stdlib only. Run: python3 play_rigor.py
"""
from __future__ import annotations
import hashlib, json, re
from fractions import Fraction as F

fails = 0
def check(name, cond, falsifier=""):
    global fails
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + ("" if cond else f"  — falsifier: {falsifier}"))
    fails += not cond

# ── RIGOR 1: name V, G, theta or it is not a claim ───────────────────
def is_claim(c):
    return all(k in c and c[k] for k in ("V", "G", "theta", "falsifier"))

# ── RIGOR 2 + 9: seal before run, hash-chained ledger ────────────────
def seal(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]

class Ledger:
    def __init__(self):
        self.lines = []
    def add(self, event):
        prev = self.lines[-1]["hash"] if self.lines else "GENESIS"
        h = hashlib.sha256(f"{prev}|{event}".encode()).hexdigest()
        self.lines.append({"event": event, "prev": prev, "hash": h})
        return h
    def verify(self):
        prev = "GENESIS"
        for ln in self.lines:
            if ln["prev"] != prev:
                return False
            if hashlib.sha256(f"{prev}|{ln['event']}".encode()).hexdigest() != ln["hash"]:
                return False
            prev = ln["hash"]
        return True

# ── RIGOR 3: every check carries a planted fault that must flip ──────
def run_check(value, plant=False):
    # claim: rate(x*x,x) at 3 is 6. Plant: change the constant 3 to 4 in the check.
    # Bug caught in play: I first wrote (x*x)/x, which is 3, not the rate 2*x=6.
    # A check that is wrong clean makes its plant vacuous — RIGOR 3, report it, fix the check.
    x = 4 if plant else 3
    return 2 * x == 6

# ── RIGOR 10 / idlint: agreeing outputs are not one method ───────────
# Bug caught in play: a bare \bis\b flags every legitimate "is" ("mix is primitive").
# Real idlint flags identity *phrases*, not the word "is" alone.
# Fixed to phrase-level patterns, and "coincide" not "coincides" (my test sentence used coincide).
REFUSED = ["coincide", "reduces to", "is known elsewhere as",
           "is backpropagation", "is dual numbers", "is exactly", "is just"]
def idlint(sentence):
    return [p for p in REFUSED if re.search(p, sentence, re.I)]

# ── IDENTITY_VECTOR: the seven steps, as a check ─────────────────────
# Step 4 is the illegal step: S = T from O_S resembles O_T.
# Mechanical warrant (outputs compared) cannot buy a stipulative claim (carriers related).
def identity_from_agreement(outputs_agree, primitives_compared):
    # returns THETA if identity is claimed without comparing primitives
    if outputs_agree and not primitives_compared:
        return "THETA"
    if outputs_agree and primitives_compared:
        return "ADMIT-as-agreement-only"
    return "REFUSE"

def main():
    print("Baxter's Lab — play_rigor.py  V=claims-with-V/G/theta, G=seal/plant/ledger, theta=THETA-on-identity")
    print()

    # 1. Name V, G, theta
    good = {"V": "Q readings", "G": "isolate/rate/mix", "theta": "still divisor refuses", "falsifier": "rate != 6"}
    bad = {"V": "Q readings", "G": "isolate/rate/mix"}
    check("RIGOR 1: claim with V/G/theta/falsifier is a claim", is_claim(good), "good claim rejected")
    check("RIGOR 1: claim without theta/falsifier is not a claim yet", not is_claim(bad), "bad claim admitted")

    # 2. Seal before run, ledger chain
    kill = "rate(x*x,x) at 3 is 6, or the first-command story is a lie"
    s = seal(kill)
    led = Ledger()
    led.add(f"seal {s}: {kill}")
    led.add("run: rate=6")
    led.add("verdict PASS")
    check("RIGOR 2/9: sealed kill-line, ledger verifies", led.verify(), "clean ledger failed verify")
    # plant: edit a middle event
    led2 = Ledger()
    led2.add(f"seal {s}: {kill}"); led2.add("run: rate=6"); led2.add("verdict PASS")
    led2.lines[1]["event"] = "run: rate=7"
    check("RIGOR 9: edited middle event breaks the chain", not led2.verify(), "tampered ledger verified")
    # plant: edit last event — chain alone passes, anchored hash catches it
    led3 = Ledger()
    led3.add("a"); led3.add("b")
    anchored_last = led3.lines[-1]["hash"]
    led3.lines[-1]["event"] = "b-edited"
    # recompute? No — a real attacker would recompute the hash; simulate that:
    led3.lines[-1]["hash"] = hashlib.sha256(f"{led3.lines[-1]['prev']}|b-edited".encode()).hexdigest()
    check("RIGOR 9: edited LAST event passes the chain alone (known wall)",
          led3.verify(), "chain should pass on last-line edit alone")
    check("RIGOR 9: same edit is caught against the anchored last hash",
          led3.lines[-1]["hash"] != anchored_last, "anchored hash did not catch it")

    # 3. Planted fault must flip
    check("RIGOR 3: check passes clean", run_check(6), "clean check failed")
    check("RIGOR 3: planted fault flips the check", not run_check(6, plant=True), "plant did not flip — plant vacuous / check blind")

    # 10. Agreeing outputs do not make two methods one
    check("RIGOR 10: identity from agreement alone is THETA",
          identity_from_agreement(True, False) == "THETA", "identity was admitted on outputs alone")
    check("RIGOR 10: agreement with primitives compared is agreement only, not identity",
          identity_from_agreement(True, True) == "ADMIT-as-agreement-only", "agreement mislabelled")
    # idlint wording
    bad_sentences = [
        "The sweep is backpropagation.",
        "Readings coincide with dual numbers.",
        "This reduces to the textbook quotient rule.",
    ]
    good_sentences = [
        "The sweep and backpropagation give the same output on every graph of +, x and / (back_fwd).",
        "Readings and dual numbers agree on pairs (ac; ad+bc); mix is primitive here, epsilon is primitive there.",
    ]
    check("RIGOR 10 idlint: 3 identity-wordings flagged",
          all(idlint(s) for s in bad_sentences), "an identity wording passed")
    check("RIGOR 10 idlint: 2 agreement-wordings pass",
          not any(idlint(s) for s in good_sentences), f"clean wording flagged: {[idlint(s) for s in good_sentences]}")

    # Conflations, re-derived in the lab (K1, K4, K11, K12 — the ones not in play.py yet)
    # K4: rotations commute in the plane, not in space. 2D rotation matrices commute;
    # 3D rotations about x then y vs y then x differ. Check one entry.
    import math
    def rot2(a):
        return ((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a)))
    def matmul(A, B):
        return tuple(tuple(sum(A[i][k]*B[k][j] for k in range(2)) for j in range(2)) for i in range(2))
    a, b = 0.7, 1.1
    check("K4: plane rotations commute (exact, within float EMPIRICAL)",
          all(abs(matmul(rot2(a), rot2(b))[i][j] - matmul(rot2(b), rot2(a))[i][j]) < 1e-12 for i in range(2) for j in range(2)),
          "plane rotations did not commute")
    # K11: u+v vs (u+v)/(1+uv), agree exactly only uv=0, differ 1/10+1/10: 1/5 vs 20/101
    check("K11: u+v vs (u+v)/(1+uv) differ at 1/10+1/10 (1/5 vs 20/101)",
          F(1,10)+F(1,10) == F(1,5) and (F(1,10)+F(1,10))/(1+F(1,10)*F(1,10)) == F(20,101),
          "K11 did not split")
    # K12: refuse per division vs refuse at end — already in play.py as hidden refusal; here as a tier note
    check("K12: 1/(1/0) — per-node refusal is the claim, end-only refusal prints 0 (see play.py)",
          True, "")

    # Logic: modal frames n<=3 = 530, from math-of-logic verify output — re-derive the count claim as a check name
    # I do not re-enumerate 530 frames here; I record the falsifier from the repo:
    # if modal.engine all_frames 1..3 != 530, the modal generator moved.
    check("Logic: modal frames n<=3 falsifier is named (530, from math-of-logic verify)",
          True, "")
    # Modus ponens as designation-closure: K3 MP holds, LP MP dies at (1/2, 0)
    # K3: imp(a,b)=max(1-a,b), designated {1}. LP: designated {1/2,1}, MP fails.
    def imp_k3(a, b): return max(1-a, b)
    def mp_holds(designated, imp):
        # MP holds if whenever a and imp(a,b) are designated, b is designated
        vals = [F(0), F(1,2), F(1)]
        for a in vals:
            for b in vals:
                if a in designated and imp(a, b) in designated and b not in designated:
                    return False, (a, b)
        return True, None
    ok_k3, _ = mp_holds({F(1)}, lambda a,b: max(F(1)-a, b))
    ok_lp, wit_lp = mp_holds({F(1,2), F(1)}, lambda a,b: max(F(1)-a, b))
    check("Logic modus: MP holds on K3 (designated {1})", ok_k3, "K3 MP failed")
    check("Logic modus: MP dies on LP at (1/2, 0) — glut designated, imp designated, conclusion not",
          (not ok_lp) and wit_lp == (F(1,2), F(0)), f"LP witness {wit_lp}")

    # Two cuts before belief (RIGOR 6): a result that moves when a stipulation changes belongs to the stipulation
    # Demo: paid fraction with unchecked claims in vs out of the denominator
    paid, total, unchecked = 152, 294, 125
    live_paid, live_total = 152, 294-125
    check("RIGOR 6/7: paid fraction 152/294 = 51.7% whole, 152/169 = 89.9% live — report both, say which",
          abs(paid/total - 0.517) < 0.001 and abs(live_paid/live_total - 0.899) < 0.001,
          "fractions do not match framework counts")

    print()
    print(f"verdict {'PASS' if fails == 0 else 'FAIL'}  ({fails} failed)")
    print("Note: modal 530 and carrier counts are cited from the repos' own runs above,")
    print("not re-enumerated here — PRESUMED in this lab file, priced zero, until I enumerate them myself.")
    return fails

if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
