# Geocentric, Over-Engineered

Files: SEAL.md (bars, sealed pre-fit), geo.py (truth + ladder + auction),
results.json (producer output), check_geo.py (bar checker, run from
anywhere), build_page.py -> index.html (three.js machinery viewer,
WebXR button included), REPORT.md (debt ledger), shots/ (renders).

Run: `python3 geo.py && python3 check_geo.py && python3 build_page.py`

## S12 integration steps (VR playground; vr/ not edited here)

1. Copy the DATA block and posAt() machinery from index.html into a new
   vr station module following the S8–S10 pattern (viewpoint `s12`,
   gaze pads: NEXT RUNG, NEXT PLANET, HOME; home-row travel pad S12 GEO).
2. Draw rings as torus/ring meshes around the rig origin (Earth), spokes
   as line segments chained epicycle-on-epicycle, tracer as a fading
   line strip so the retrograde loop closes visibly.
3. Readout board line: `S12 <planet> <rung>: <params> params, <rms>'`
   from results.json — the debt readable in-headset.
4. Extend check_vr.py with s12 checks + plants (rung pad removal flips;
   Earth-offset plant: move centre off Earth and require the readout to
   refuse the "geocentric" label — premise-use for the station's claim).
5. Verdict wanted from James in-headset: does the tower read as
   machinery, and does the retrograde loop land as engineering?
