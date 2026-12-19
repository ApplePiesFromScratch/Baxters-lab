"""RATE v9 diagnostic: price the B1 shortfall on the evolved config.

Cut: evolved config at full precision from rate9_run.log (printed
repr), readings via rate_wave9.py procedures (readings/flow_agree/
wave_agree/place_scores). Anchor: re-read must reproduce the log's
FLOW line (flow 0.854, G1 0.843, G2 0.864) within 0.002 or refuse.
Oracle swaps price sensitivity, not attainability (v8 diag rule).
"""
import math
import rate_wave9 as m

EVOLVED = (109.99373832502566, [(709.1019076185729, 100.50444465452657, 1.0, 0.18644753517956955, 0.38241497656062545), (1078.6934330657375, 104.80518141222412, 1.0, 0.13147289027137582, 0.26860845663189153), (2474.979421323808, 105.61283948194206, 1.0, 0.2860435543747179, 0.337574852807948), (3246.4274487922144, 211.56856972538782, 1.0, 0.10300570205965746, 0.0), (510.49351928837535, 174.34006673813477, 1.0, 0.2033219767612627, 0.4319817521299145)])

def final_readings(cfg):
    rd = m.readings(cfg)
    return m.flow_agree(rd), m.wave_agree(rd, "G1"), m.wave_agree(rd, "G2")

fa, w1, w2 = final_readings(EVOLVED)
print(f"anchor re-read: flow={fa:.3f} G1={w1:.3f} G2={w2:.3f} (log: 0.854/0.843/0.864)")
assert abs(fa - 0.854) < 0.002 and abs(w1 - 0.843) < 0.002 and abs(w2 - 0.864) < 0.002, "anchor mismatch -- refuse diag"

print("\nper-place min scores (evolved):")
for k in range(5):
    s1, s2 = m.place_scores(EVOLVED, k)
    print(f"  place {k}: G1={s1:.3f} G2={s2:.3f} min={min(s1,s2):.3f}")

print("\noracle full-place swaps (target place k in, rest evolved):")
for k in range(5):
    places = list(EVOLVED[1]); places[k] = m.TARGET[1][k]
    fa, w1, w2 = final_readings((EVOLVED[0], places))
    s1, s2 = m.place_scores((EVOLVED[0], places), k)
    print(f"  swap place {k}: flow={fa:.3f} G1wave={w1:.3f} G2wave={w2:.3f} place{k} min={min(s1,s2):.3f}")

print("\nplace-0 F sweep (others evolved; min score + final waves):")
best = None
for F in range(680, 761, 10):
    p0 = (float(F),) + EVOLVED[1][0][1:]
    cfg = (EVOLVED[0], [p0] + list(EVOLVED[1][1:]))
    s1, s2 = m.place_scores(cfg, 0)
    fa, w1, w2 = final_readings(cfg)
    print(f"  F={F}: place0 min={min(s1,s2):.3f} (G1={s1:.3f} G2={s2:.3f}) final G1={w1:.3f} G2={w2:.3f}")
    if best is None or min(s1, s2) > best[0]:
        best = (min(s1, s2), F)
print(f"  best F by place0 min: {best}")

print("\nplace-0 coordinate probe (one param at a time toward target):")
names = ("F", "B", "g", "beta", "gamma")
for j in range(5):
    p0 = list(EVOLVED[1][0]); p0[j] = m.TARGET[1][0][j]
    if j == 2:
        p0[j] = 1.0  # gauge
    cfg = (EVOLVED[0], [tuple(p0)] + list(EVOLVED[1][1:]))
    s1, s2 = m.place_scores(cfg, 0)
    fa, w1, w2 = final_readings(cfg)
    print(f"  {names[j]}->target: place0 min={min(s1,s2):.3f} final G1={w1:.3f} G2={w2:.3f}")

print("\ncoordinate-ascent probe on place-0 min score (deterministic, flow-only):")
p0 = list(EVOLVED[1][0])
def p0min(p):
    s1, s2 = m.place_scores((EVOLVED[0], [tuple(p)] + list(EVOLVED[1][1:])), 0)
    return min(s1, s2)
cur = p0min(p0)
for scale in (0.04, 0.02, 0.01, 0.005, 0.002):
    improved = True
    while improved:
        improved = False
        for j, (lo, hi, logstep) in enumerate(((150.0, 3600.0, True), (30.0, 320.0, True), (1.0, 1.0, False), (0.0, 0.35, False), (0.0, 0.7, False))):
            if j == 2:
                continue
            for sgn in (1, -1):
                old = p0[j]
                nv = max(lo, min(hi, old * math.exp(sgn * scale))) if logstep else max(lo, min(hi, old + sgn * scale * (0.35 if j == 3 else 0.7)))
                if nv == old:
                    continue
                p0[j] = nv
                sc = p0min(p0)
                if sc > cur + 1e-4:
                    cur, improved = sc, True
                else:
                    p0[j] = old
    print(f"  scale={scale}: place0 min={cur:.3f} p0={tuple(round(x,3) for x in p0)}")
fa, w1, w2 = final_readings((EVOLVED[0], [tuple(p0)] + list(EVOLVED[1][1:])))
print(f"  after place0 ascent: final flow={fa:.3f} G1={w1:.3f} G2={w2:.3f} (downstream still evolved-for-old-place0)")
print(f"executed: {m.executed}")
