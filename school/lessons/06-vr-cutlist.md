# Lesson 06 exercise — VR playground cut list (2026-12-15)

The live-artifact exercise for lesson 06: name every cut the VR
playground is read on, and which readings hold on which cut. A
reading taken on one row is not evidence for another row.

| Cut | Surface | Readings that hold here | Readings that do NOT transfer |
|---|---|---|---|
| node-math | `test_math.mjs` under node | heading books a²+b²=625^latch close (2000 turns), float32 ghost drift, β rate 1/9 vs secant 0.0952, champion splits at 51, refusal exactly at x=−1, dwell logic | anything visual: label placement, readability, pad feel |
| desktop-overview | browser window, all 7 stations in view | stations run, readouts update, S5/S6/S7 actions fire (2026-12-14 inspection) | label legibility was a FAIL here (S6/S7 behind foreground, labels colliding) — a desktop-cut defect, not a math defect |
| phone-narrow | ≤480px viewport | page loads, stations run | readout panel + station buttons were hidden here (2026-12-14) — phone-cut defect; desktop PASS never covered it |
| headset-immersive | Quest Browser WebXR, gaze dwell | NOTHING YET — no reading has been taken on this cut | every row above. Desktop/phone/node PASS is not a headset reading; pad reach, dwell feel, viewpoint readability are James's readings to take |
| file-version | lab `vr/index.html` vs hosted artifact | lab: world-fixed pads, S6/S7 auto-play. hosted: gaze console low in view, manual S5–S7 | a fix verified on one file is not verified on the other until re-checked there (the v2/v3 overwrite was this cut, missed) |

Rule earned (EMPIRICAL, from CUT-SLIP cases a–d): before quoting a
VR verdict, say the cut in the same sentence — "PASS on node-math
and desktop-overview; phone-narrow defect open; headset-immersive
unread." Any shorter sentence is two cuts pretending to be one.

Falsifier: a future VR claim of mine that quotes a verdict without
its cut, or a defect found on a cut this list says was covered.
