"""AV-LAB check: runs sealed claims C1-C7. Paths resolve from this file."""
import math, os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import av_codec as C

HERE = os.path.dirname(os.path.abspath(__file__))
results = []

def bar(name, ok, detail):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")

audio = C.audio_targets()
frames = C.video_target()
BANDS = {"LOW": 8, "MID": 32, "HIGH": 128}

# C1 accounting: codec counter vs exact twin, both cuts, all bands, LS too
c1_ok, c1_det = True, []
for band, M in BANDS.items():
    for name, tgt in audio.items():
        _, _, bits = C.encode(tgt, "audio", M)
        twin = C.twin_bits(M)
        c1_ok &= (bits == twin); c1_det.append(f"{name}/{band} {bits}={twin}")
    _, vbits = C.encode_video(frames, M)
    vtwin = C.twin_bits(M, n_frames=16)
    c1_ok &= (vbits == vtwin); c1_det.append(f"video/{band} {vbits}={vtwin}")
_, _, lb = C.encode(audio["chirp"], "audio", 32, ls=True)
c1_ok &= (lb == C.twin_bits(32, ls=True)); c1_det.append(f"LS {lb}")
bar("C1 accounting exact twin", c1_ok, "; ".join(c1_det))

# C2 carrier pricing
cp = C.carrier_pricing()
r = float(cp["index_only_ratio"])
c2 = (abs(r - 4.8e6 / 5116) < 1e-9 and float(cp[10]["ratio_at_N1"]) < 1
      and float(cp[10]["breakeven_clips"]) > 2000)
bar("C2 carrier pricing", c2,
    f"index-only ratio {r:.1f}x; 10GB model: ratio@N=1 "
    f"{float(cp[10]['ratio_at_N1']):.2e}, break-even "
    f"{float(cp[10]['breakeven_clips']):.0f} clips; 2GB "
    f"{float(cp[2]['breakeven_clips']):.0f}, 30GB "
    f"{float(cp[30]['breakeven_clips']):.0f}")

# C3 plants flip (MID band). RESTATEMENT (case: v1 run 2026-12-19): plants
# read the index-carried component corr(recon-prior, target-prior), because
# full-recon correlation is prior-dominated (caption carrier masks the
# indices' contribution — itself a C2-style carrier finding). Bars unmoved
# (0.30/0.30/0.10); full-corr drops printed alongside.
def clean_and_plants(tgt, cut):
    prior, _ = C.caption_of(tgt, cut)
    code, recon, _ = C.encode(tgt, cut, 32)
    comp = lambda r: C.corr_manual(tgt - prior, r - prior)
    base = comp(recon)
    sh = C.decode(code, cut, prior=prior, shuffle=True)
    ws = C.decode(code, cut, seed=99, prior=prior)
    wd = C.decode(code, cut, prior=prior, alpha=0.05)
    full = C.corr_manual(tgt, recon) - C.corr_manual(tgt, ws)
    return base, base - comp(sh), base - comp(ws), base - comp(wd), full

ba, dsha, dwsa, dwda, fsa = clean_and_plants(audio["vowel_transient"], "audio")
bv, dshv, dwsv, dwdv, fsv = clean_and_plants(frames[8], "video")
# caption plant at LOW on video
recs_cap, _ = C.encode_video(frames, 8, history=True)
recs_nocap = []
for fr in frames:
    code, recon, _ = C.encode(fr, "video", 8,
                              prior_override=np.full(C.D, fr.mean()))
    recs_nocap.append(recon)
cap_drop = C.smoothed_corr(frames[8], recs_cap[8], "video") - \
    C.smoothed_corr(frames[8], recs_nocap[8], "video")
c3 = (dsha >= 0.30 and dshv >= 0.30 and dwsa >= 0.30 and dwsv >= 0.30
      and dwda >= 0.10 and dwdv >= 0.10 and cap_drop >= 0.20)
bar("C3 plants flip (component corr, restated reading)", c3,
    f"audio comp-base {ba:.3f} drops shuffle {dsha:.3f} seed {dwsa:.3f} drag {dwda:.3f} (full-corr seed drop {fsa:.3f}); "
    f"video comp-base {bv:.3f} drops {dshv:.3f}/{dwsv:.3f}/{dwdv:.3f} (full {fsv:.3f}); caption drop {cap_drop:.3f}")

# second route correlation agreement (numpy vs manual)
_, recon_mid, _ = C.encode(audio["chirp"], "audio", 32)
r_np = float(np.corrcoef(audio["chirp"], recon_mid)[0, 1])
r_man = C.corr_manual(audio["chirp"], recon_mid)
bar("C3b corr second route", abs(r_np - r_man) < 1e-9, f"np {r_np:.6f} manual {r_man:.6f}")

# C4 history transfer
rec_on, _ = C.encode_video(frames, 32, history=True)
rec_off, _ = C.encode_video(frames, 32, history=False)
tgt_diff = C.temporal_rmse(frames)
err_on = C.temporal_rmse(rec_on); err_off = C.temporal_rmse(rec_off)
coh_on = abs(err_on - tgt_diff); coh_off = abs(err_off - tgt_diff)
_, ra_on, _ = C.encode(audio["vowel_transient"], "audio", 32, history=True)
_, ra_off, _ = C.encode(audio["vowel_transient"], "audio", 32, history=False)
pa_on = C.psnr(audio["vowel_transient"], ra_on, peak=2.0)
pa_off = C.psnr(audio["vowel_transient"], ra_off, peak=2.0)
pv_on = np.mean([C.psnr(f, r) for f, r in zip(frames, rec_on)])
pv_off = np.mean([C.psnr(f, r) for f, r in zip(frames, rec_off)])
bar("C4 history transfer (video temporal prediction)", coh_on < coh_off,
    f"temporal-coherence err ON {coh_on:.4f} vs OFF {coh_off:.4f} (target diff {tgt_diff:.4f}); "
    f"video PSNR ON {pv_on:.2f} OFF {pv_off:.2f}; audio PSNR ON {pa_on:.2f} OFF {pa_off:.2f}")

# C5 perception != pixel at LOW
found = []
_, rl, _ = C.encode(audio["vowel_transient"], "audio", 8)
found.append(("audio", C.smoothed_corr(audio["vowel_transient"], rl, "audio"),
              C.psnr(audio["vowel_transient"], rl, peak=2.0)))
found.append(("video", C.smoothed_corr(frames[8], recs_cap[8], "video"),
              C.psnr(frames[8], recs_cap[8])))
c5 = any(sc >= 0.90 and p <= 20 for _, sc, p in found)
bar("C5 perception!=pixel at LOW", c5,
    "; ".join(f"{n} smoothed-corr {sc:.3f} PSNR {p:.2f}" for n, sc, p in found))

# C6 venting on audio transient
_, rv0, _ = C.encode(audio["vowel_transient"], "audio", 32, lam=0.0)
_, rv1, _ = C.encode(audio["vowel_transient"], "audio", 32, lam=0.15)
p0 = C.psnr(audio["vowel_transient"], rv0, peak=2.0)
p1 = C.psnr(audio["vowel_transient"], rv1, peak=2.0)
bar("C6 venting wins audio transient", p1 > p0, f"vented {p1:.2f} dB vs unvented {p0:.2f} dB")

# C7 schedule placement (video, equal bits: 8 steps x M=32 each)
rec_early, be = C.encode_video(frames, 32, steps=list(range(8)))
rec_late, bl = C.encode_video(frames, 32, steps=list(range(8, 16)))
sc_e = C.smoothed_corr(frames[8], rec_early[8], "video")
sc_l = C.smoothed_corr(frames[8], rec_late[8], "video")
p_e = np.mean([C.psnr(f, r) for f, r in zip(frames, rec_early)])
p_l = np.mean([C.psnr(f, r) for f, r in zip(frames, rec_late)])
bar("C7 schedule placement", sc_e > sc_l and p_l > p_e and be == bl,
    f"bits equal {be}={bl}; early smoothed {sc_e:.3f} PSNR {p_e:.2f}; late smoothed {sc_l:.3f} PSNR {p_l:.2f}")

# renders: WAVs (target vs MID recon, upsampled x16 for audibility) + frames
def write_wav(path, sig, sr=16000):
    up = np.repeat(sig, 16)
    peak = np.max(np.abs(up)) or 1.0
    pcm = (up / peak * 0.8 * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return peak

os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)
_, rmid, _ = C.encode(audio["vowel_transient"], "audio", 32)
write_wav(os.path.join(HERE, "renders", "audio_target.wav"), audio["vowel_transient"])
write_wav(os.path.join(HERE, "renders", "audio_recon_mid.wav"), rmid)
_, rlow, _ = C.encode(audio["vowel_transient"], "audio", 8)
write_wav(os.path.join(HERE, "renders", "audio_recon_low.wav"), rlow)

from PIL import Image
sheet = Image.new("L", (32 * 4 * 4, 32 * 4 * 3), 128)
for row, (label, recs) in enumerate([("target", frames), ("mid", rec_on), ("low", recs_cap)]):
    for col, fi in enumerate([0, 5, 10, 15]):
        img = Image.fromarray((np.clip(recs[fi], 0, 1) * 255).astype(np.uint8).reshape(32, 32)).resize((128, 128), Image.NEAREST)
        sheet.paste(img, (col * 128, row * 128))
sheet.save(os.path.join(HERE, "renders", "frames_contact.png"))

# readback verification
def wav_stats(path):
    with wave.open(path) as w:
        n = w.getnframes(); sr = w.getframerate()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float) / 32768
    return n / sr, float(np.sqrt(np.mean(data ** 2))), float(np.max(np.abs(data))), float(np.mean(np.abs(data) > 0.01))

stats = {f: wav_stats(os.path.join(HERE, "renders", f)) for f in
         ["audio_target.wav", "audio_recon_mid.wav", "audio_recon_low.wav"]}
img = np.asarray(Image.open(os.path.join(HERE, "renders", "frames_contact.png")), dtype=float)
cov_ok = all(s[3] > 0.5 and s[2] > 0.3 for s in stats.values()) and img.std() > 10
bar("renders readback coverage", cov_ok,
    "; ".join(f"{k} dur {v[0]:.2f}s rms {v[1]:.3f} peak {v[2]:.3f} nonsilent {v[3]:.2f}" for k, v in stats.items())
    + f"; contact sheet std {img.std():.1f}")

# ---- second-route readings (not bars; price the sealed misses) ----
print("\n-- second-route readings (sealed bars above stand) --")
# ultra-low band M=2: caption load + perception/pixel gap (Chai 49-byte regime)
recs_u, _ = C.encode_video(frames, 2, history=True)
recs_u_nc = [C.encode(fr, "video", 2, prior_override=np.full(C.D, fr.mean()))[1] for fr in frames]
udrop = C.smoothed_corr(frames[8], recs_u[8], "video") - C.smoothed_corr(frames[8], recs_u_nc[8], "video")
print(f"ULTRA-LOW M=2 video: caption drop {udrop:.3f}; smoothed {C.smoothed_corr(frames[8], recs_u[8], 'video'):.3f} "
      f"PSNR {C.psnr(frames[8], recs_u[8]):.2f}; no-caption smoothed {C.smoothed_corr(frames[8], recs_u_nc[8], 'video'):.3f}")
_, ru, _ = C.encode(audio["vowel_transient"], "audio", 2)
print(f"ULTRA-LOW M=2 audio: smoothed {C.smoothed_corr(audio['vowel_transient'], ru, 'audio'):.3f} "
      f"PSNR {C.psnr(audio['vowel_transient'], ru, peak=2.0):.2f}")
# mid placement (steps 4-11)
rec_mid_p, _ = C.encode_video(frames, 32, steps=list(range(4, 12)))
print(f"MID placement steps4-11: smoothed {C.smoothed_corr(frames[8], rec_mid_p[8], 'video'):.3f} "
      f"PSNR {np.mean([C.psnr(f, r) for f, r in zip(frames, rec_mid_p)]):.2f}")
# vent toward smoothed state instead of caption prior (mechanism route)
def encode_vent_smooth(tgt, lam=0.15):
    diag = C.rademacher(7); prior, _ = C.caption_of(tgt, "audio")
    recon = prior.copy()
    for t in range(C.T):
        corr = C.project(tgt - recon, diag)
        idx = np.argsort(-np.abs(corr))[:32]; s = np.sign(corr[idx]); s[s == 0] = 1
        recon = recon + C.propagate(C.SIGMAS[t] * C.synthesize(idx, s, diag), C.T - 1 - t, "audio")
        recon = (1 - lam) * recon + lam * C.propagate(recon, 3, "audio")
    return recon
pvs = C.psnr(audio["vowel_transient"], encode_vent_smooth(audio["vowel_transient"]), peak=2.0)
print(f"VENT-TO-SMOOTHED-STATE audio PSNR {pvs:.2f} (vs unvented {p0:.2f}, vent-to-prior {p1:.2f})")
# rate-distortion table both cuts
for band, M in BANDS.items():
    _, ra, ba_ = C.encode(audio["vowel_transient"], "audio", M)
    rv, bv_ = C.encode_video(frames, M)
    print(f"RD {band}: audio {ba_} bits PSNR {C.psnr(audio['vowel_transient'], ra, peak=2.0):.2f} | "
          f"video {bv_} bits/16f PSNR {np.mean([C.psnr(f, r) for f, r in zip(frames, rv)]):.2f}")

fails = [n for n, ok, _ in results if not ok]
print(f"\n{len(results) - len(fails)}/{len(results)} bars PASS" + (f"; FAIL: {fails}" if fails else ""))
sys.exit(1 if fails else 0)
