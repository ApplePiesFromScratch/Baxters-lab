#!/usr/bin/env python3
"""check_vr.py — VR playground static check with plants.

V: vr/index.html text. G: structural reads plus geometry re-derived
from the file's own label/viewpoint/readout coordinates. θ: WebXR
entry, exact heading constants, books readout, learner target, and
the three presentation cuts must all hold — desktop-overview (no
label boxes overlap from home), phone-narrow (<=480px HUD scrolls,
readout/buttons never hidden), headset-immersive (readout board
clears every station label from home and each station viewpoint);
plants (VRButton removed, constants altered, a label moved onto
another, the board lowered, phone scroll removed) must flip.
Paths __file__-relative.
"""
import math, pathlib, re, sys

HTML = (pathlib.Path(__file__).resolve().parent / "index.html").read_text(encoding="utf-8")

def _labels(t):
    return [(m.group(1), float(m.group(2)), float(m.group(3)), float(m.group(4)))
            for m in re.finditer(r"label\('([^']+)',\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+)\)", t)]

def _vec(t, name):
    m = re.search(name + r": new THREE\.Vector3\((-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+)\)", t)
    return tuple(float(x) for x in m.groups()) if m else None

def _ang(cam, p):
    dx, dy, dz = p[0]-cam[0], p[1]-cam[1], p[2]-cam[2]
    dist = math.sqrt(dx*dx + dy*dy + dz*dz)
    return (math.degrees(math.atan2(dx, -dz)),
            math.degrees(math.atan2(dy, math.hypot(dx, dz))), dist)

def _label_scale(t):
    m = re.search(r"sp\.scale\.set\(([\d.]+),([\d.]+),1\)", t)
    return (float(m.group(1)), float(m.group(2))) if m else None

def geometry_ok(t):
    """Desktop-overview cut: no two label boxes overlap from home."""
    labels, home, scale = _labels(t), _vec(t, "home"), _label_scale(t)
    if len(labels) < 7 or home is None or scale is None:
        return False
    lw, lh = scale
    boxes = []
    for name, x, y, z in labels:
        az, el, d = _ang(home, (x, y, z))
        boxes.append((az, el, math.degrees(math.atan((lw/2)/d)),
                      math.degrees(math.atan((lh/2)/d))))
    for i in range(len(boxes)):
        for j in range(i+1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if abs(a[0]-b[0]) < a[2]+b[2] and abs(a[1]-b[1]) < a[3]+b[3]:
                return False
    return True

def readout_clear_ok(t):
    """Headset-immersive cut: the readout board (rig-fixed, so the
    same angles from every viewpoint) covers no label from home,
    and no station's own label from that station's viewpoint."""
    home, scale = _vec(t, "home"), _label_scale(t)
    pm = re.search(r"readoutSprite\.position\.set\((-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+)\)", t)
    sm = re.search(r"readoutSprite\.scale\.set\(([\d.]+),\s*([\d.]+),\s*1\)", t)
    if home is None or scale is None or not pm or not sm:
        return False
    rp = tuple(float(x) for x in pm.groups())
    rw, rh = float(sm.group(1)), float(sm.group(2))
    lw, lh = scale
    raz = math.degrees(math.atan2(rp[0], -rp[2]))
    rel = math.degrees(math.atan2(rp[1], math.hypot(rp[0], rp[2])))
    rd = math.sqrt(sum(v*v for v in rp))
    rhw = math.degrees(math.atan((rw/2)/rd))
    rhh = math.degrees(math.atan((rh/2)/rd))
    def clear(cam, p):
        az, el, d = _ang(cam, p)
        lhw = math.degrees(math.atan((lw/2)/d))
        lhh = math.degrees(math.atan((lh/2)/d))
        return not (abs(az-raz) < rhw+lhw and abs(el-rel) < rhh+lhh)
    labels = _labels(t)
    if not all(clear(home, (x, y, z)) for _, x, y, z in labels):
        return False
    for vp, frag in {"s4": "4 heading", "s5": "5 rate",
                     "s6": "6 identity", "s7": "7 refusal",
                     "s8": "8 love", "s9": "9 anxious",
                     "s10": "10 mycelium", "s11": "11 morning"}.items():
        cam = _vec(t, vp)
        lab = [p for p in labels if p[0].startswith(frag)]
        if cam is None or not lab or not clear(cam, lab[0][1:]):
            return False
    return True

def _glyph_frac(text):
    """Fraction of the label sprite the glyphs occupy, mirroring
    label()'s auto-fit (font 64 shrinking by 4 until the text fits
    980px of the 1024px canvas; 0.55 = mean glyph advance / font
    size for bold system-ui, a slight overestimate = stricter)."""
    fs = 64
    while len(text)*0.55*fs > 980 and fs > 20:
        fs -= 4
    return min(1.0, len(text)*0.55*fs/1024)

def hud_clear_ok(t):
    """Desktop-overview cut at 1280x800: the DOM HUD (left 12 +
    max-width + padding 28) occludes 3D labels left of its right
    edge. Every left-side label's glyphs must clear that edge.
    (v5's first cut put S6 at x=-4.4; the screenshot caught its
    label behind the HUD — a DOM-cut reading the 3D-only geometry
    check could not see.)"""
    m = re.search(r"#hud \{[^}]*max-width:(\d+)px", t)
    mid = re.search(r"@media \(max-width:1100px\) \{\s*#hud \{ max-width:(\d+)px", t)
    home, scale = _vec(t, "home"), _label_scale(t)
    if not m or not mid or home is None or scale is None:
        return False
    lw, lh = scale
    # Two named desktop cuts: 1280x800 (base HUD width) and
    # 1024x768 (mid-width HUD width). As the window narrows the
    # HUD's right edge moves toward view centre in angle.
    for width, height, hud_max in [(1280, 800, int(m.group(1))),
                                   (1024, 768, int(mid.group(1)))]:
        edge_px = 12 + hud_max + 28
        az_edge = math.degrees(math.atan(
            ((edge_px/width)*2 - 1) * math.tan(math.radians(35)) * (width/height)))
        for name, x, y, z in _labels(t):
            az, el, d = _ang(home, (x, y, z))
            if az >= 0:
                continue  # right side carries no HUD
            ghw = math.degrees(math.atan((lw/2)/d)) * _glyph_frac(name)
            if az - ghw < az_edge:
                return False
    return True

def phone_ok(t):
    """Phone-narrow cut: <=480px HUD scrolls; readout/buttons kept."""
    style = t.split("</style>")[0]
    return ("@media (max-width:480px)" in t and "overflow-y:auto" in t
            and "max-height:62vh" in t and "display:none" not in style
            and 'id="readout"' in t and 'class="btnrow"' in t)

def checks(t):
    return {
        # v8 (case: James's headset reading 2026-12-19 — stock VRButton
        # said VR NOT SUPPORTED inside an embedded view): entry must
        # probe support, request immersive-vr, and offer the full-page
        # escape when embedded. Stricter than the v7 VRButton string.
        "webxr_button": ("vrProbe();" in t and "requestSession('immersive-vr'" in t
                         and "OPEN FULL PAGE FOR VR" in t
                         and "renderer.xr.enabled" in t),
        "exact_heading": "rotPair" in t and "625n" in t,
        "bigint_pairs": "7n*v[0]" in t and "24n*v[1]" in t,
        "books_readout": "clamp books" in t and "drift" in t,
        "learner_target": "TARGET = 7" in t,
        "no_angle_in_exact": "pairAngle" in t and "rotPair" in t,
        # v2: the DOM HUD is invisible in immersive VR, so the readout must
        # exist in-scene, controllers/pinch must step latches, entry auto-runs,
        # and the float reading of a fraction must scale before Number()
        # (overflow to NaN after ~220 turns was caught by test_math.mjs).
        "in_scene_readout": "drawReadout" in t and "readoutTex.needsUpdate" in t,
        "controller_step": "selectstart" in t and "squeezestart" in t,
        "session_autorun": "sessionstart" in t and "running = true" in t,
        "reading_scales": "BigInt(bits-60)" in t and "pairAngle" in t,
        "heading_ring": "ringStepMath" in t and "Math.fround" in t,
        "rate_lens": "rateAt" in t and "gaugeBeta" in t,
        "identity_chamber": "champion" in t and "x=51" in t,
        "refusal_boundary": "REFUSED" in t and "reading7" in t,
        # v4: hands-free. Every action that lived only on a DOM button
        # (invisible in immersive VR) must be reachable by gaze dwell,
        # and stations 4-7 must be reachable via rig viewpoints.
        "gaze_dwell": "dwellStep" in t and "DWELL_MS = 1200" in t,
        "gaze_pads": "gazePads" in t and "FLIP GAUGE" in t and "GO x=51" in t and "WALK AGAIN" in t,
        "rig_focus": "rigTarget" in t and "rig.add(camera)" in t and "VIEWPOINTS" in t,
        "hands_free_actions": "flipGauge" in t and "goOutside51" in t and "walkAgain" in t and "toggleRun" in t,
        # v5: presentation cuts. Geometry is re-derived from the
        # file's own coordinates (hunt where you read), not from a
        # second copy of the layout kept in this checker.
        "label_geometry": geometry_ok(t),
        "readout_clearance": readout_clear_ok(t),
        "hud_clearance": hud_clear_ok(t),
        "phone_narrow": phone_ok(t),
        # v6: Lux's toys as stations. S8 love equation (rate-balance
        # is not a component floor), S9 anxious math (premise-use by
        # boundary flip), S10 mycelium (carrier propagation). Each
        # must be reachable hands-free: viewpoint + gaze pads.
        "love_equation": "loveStep" in t and "COMPONENT DEAD" in t and "balance holds, component died" in t,
        "anxious_math": "anxiousRead" in t and "premise-unused" in t and "no-fixed-point" in t,
        "mycelium": "myceliumStep" in t and "myceliumStable" in t and "carriers" in t,
        "gaze_pads_v6": "COLLAPSE S" in t and "COMPENSATE" in t and "NEXT EQ" in t and "SEED" in t,
        "viewpoints_v6": all(_vec(t, v) is not None for v in ("s8", "s9", "s10")),
        "hands_free_v6": "loveCollapse" in t and "loveComp" in t and "loveFloor" in t and "anxNext" in t and "mycSeed" in t,
        # v7: S11 morning brief. The brief lives on an in-world
        # board (DOM invisible in immersive VR), paged by gaze,
        # content solely from BRIEF_PAGES so a daily swap is one
        # array. Paging clamps: boundary presses refuse, never wrap.
        "morning_brief": "BRIEF_PAGES" in t and "briefPageStep" in t and "11 morning brief" in t and "OVERNIGHT" in t,
        "gaze_pads_v7": "NEXT PAGE" in t and "PREV PAGE" in t and "S11 BRIEF" in t,
        "viewpoints_v7": _vec(t, "s11") is not None,
        "hands_free_v7": "briefNext" in t and "briefPrev" in t and "drawBrief" in t,
    }

def main():
    ok = True
    c = checks(HTML)
    for k, v in c.items():
        print(f"{'PASS' if v else 'FAIL'} VR-{k}")
        ok &= v
    p1 = not checks(HTML.replace("vrProbe();", ""))["webxr_button"]
    print(f"{'PASS' if p1 else 'FAIL'} VR-plant vrProbe removal flips webxr check")
    ok &= p1
    p2 = not checks(HTML.replace("625n", "626n"))["exact_heading"]
    print(f"{'PASS' if p2 else 'FAIL'} VR-plant heading constant change flips exact check")
    ok &= p2
    p3 = not checks(HTML.replace("drawReadout", "drawNothing"))["in_scene_readout"]
    print(f"{'PASS' if p3 else 'FAIL'} VR-plant readout removal flips in-scene check")
    ok &= p3
    p4 = not checks(HTML.replace("selectstart", "selectgone"))["controller_step"]
    print(f"{'PASS' if p4 else 'FAIL'} VR-plant controller removal flips step check")
    ok &= p4
    p5 = not checks(HTML.replace("BigInt(bits-60)", "BigInt(0)"))["reading_scales"]
    print(f"{'PASS' if p5 else 'FAIL'} VR-plant unscaled reading flips scale check")
    ok &= p5
    p6 = not checks(HTML.replace("champion", "champ10n"))["identity_chamber"]
    print(f"{'PASS' if p6 else 'FAIL'} VR-plant champion removal flips chamber check")
    ok &= p6
    p7 = not checks(HTML.replace("REFUSED", "REFUXED"))["refusal_boundary"]
    print(f"{'PASS' if p7 else 'FAIL'} VR-plant refusal removal flips boundary check")
    ok &= p7
    p8 = not checks(HTML.replace("dwellStep", "dwellGone"))["gaze_dwell"]
    print(f"{'PASS' if p8 else 'FAIL'} VR-plant dwell removal flips gaze check")
    ok &= p8
    p9 = not checks(HTML.replace("rigTarget", "rigGone"))["rig_focus"]
    print(f"{'PASS' if p9 else 'FAIL'} VR-plant rig removal flips focus check")
    ok &= p9
    p10 = not checks(HTML.replace("flipGauge", "flipGone"))["hands_free_actions"]
    print(f"{'PASS' if p10 else 'FAIL'} VR-plant gauge action removal flips hands-free check")
    ok &= p10
    p11 = not checks(HTML.replace("-1.7, 2.45, -2.95", "-2.3, 2.2, -4.6"))["label_geometry"]
    print(f"{'PASS' if p11 else 'FAIL'} VR-plant S6 label moved onto S4 flips geometry check")
    ok &= p11
    p14 = not checks(HTML.replace("-1.7, 2.45, -2.95", "-4.4, 1.62, -2.05"))["hud_clearance"]
    print(f"{'PASS' if p14 else 'FAIL'} VR-plant S6 label moved behind HUD flips HUD check")
    ok &= p14
    p12 = not checks(HTML.replace("readoutSprite.position.set(0, 1.25, -2.7)",
                                  "readoutSprite.position.set(0, 0.1, -2.7)"))["readout_clearance"]
    print(f"{'PASS' if p12 else 'FAIL'} VR-plant readout board lowered flips clearance check")
    ok &= p12
    p13 = not checks(HTML.replace("overflow-y:auto", "overflow-y:hidden"))["phone_narrow"]
    print(f"{'PASS' if p13 else 'FAIL'} VR-plant phone HUD scroll removal flips phone check")
    ok &= p13
    p15 = not checks(HTML.replace("loveStep", "loveGone"))["love_equation"]
    print(f"{'PASS' if p15 else 'FAIL'} VR-plant love step removal flips love check")
    ok &= p15
    p16 = not checks(HTML.replace("anxiousRead", "anxGone"))["anxious_math"]
    print(f"{'PASS' if p16 else 'FAIL'} VR-plant anxious read removal flips anxious check")
    ok &= p16
    p17 = not checks(HTML.replace("myceliumStep", "mycGone"))["mycelium"]
    print(f"{'PASS' if p17 else 'FAIL'} VR-plant mycelium step removal flips mycelium check")
    ok &= p17
    p18 = not checks(HTML.replace("-3.0, 1.22, -5.85", "3.0, 1.22, -5.85"))["label_geometry"]
    print(f"{'PASS' if p18 else 'FAIL'} VR-plant S8 label moved onto S9 flips geometry check")
    ok &= p18
    p19 = not checks(HTML.replace("COLLAPSE S", "COLLAPSE X"))["gaze_pads_v6"]
    print(f"{'PASS' if p19 else 'FAIL'} VR-plant collapse pad removal flips v6 pads check")
    ok &= p19
    p20 = not checks(HTML.replace("s10: new THREE.Vector3(0, 1.5, -3.6)", "s10: new THREE.Vector3(0, 1.5, -5.3)"))["readout_clearance"]
    print(f"{'PASS' if p20 else 'FAIL'} VR-plant S10 viewpoint pushed into its label flips clearance check")
    ok &= p20
    p21 = not checks(HTML.replace("BRIEF_PAGES", "BRIEF_GONE"))["morning_brief"]
    print(f"{'PASS' if p21 else 'FAIL'} VR-plant brief pages removal flips brief check")
    ok &= p21
    p22 = not checks(HTML.replace("NEXT PAGE", "NEXT GONE"))["gaze_pads_v7"]
    print(f"{'PASS' if p22 else 'FAIL'} VR-plant next-page pad removal flips v7 pads check")
    ok &= p22
    p23 = not checks(HTML.replace("4.4, 0.68, -4.45", "3.0, 1.22, -5.85"))["label_geometry"]
    print(f"{'PASS' if p23 else 'FAIL'} VR-plant S11 label moved onto S9 flips geometry check")
    ok &= p23
    p24 = not checks(HTML.replace("s11: new THREE.Vector3(4.4, 1.45, -2.7)", "s11: new THREE.Vector3(4.4, 0.55, -4.4)"))["readout_clearance"]
    print(f"{'PASS' if p24 else 'FAIL'} VR-plant S11 viewpoint pushed into its label flips clearance check")
    ok &= p24
    p25 = not checks(HTML.replace("briefNext", "briefGone"))["hands_free_v7"]
    print(f"{'PASS' if p25 else 'FAIL'} VR-plant brief action removal flips hands-free v7 check")
    ok &= p25
    print("check_vr:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
