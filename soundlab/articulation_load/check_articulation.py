"""Sealed-bar check for Articulation Load (SEAL.md, commit 357ca5f).

Rerunnable from any directory: paths resolve from this file.
Prints executed counts and per-bar verdicts; writes results.json,
three wavs, and shots/. A bar below its witness floor reads
THETA-vacuous, never PASS.
"""
import json
import os
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import articulation as art  # noqa: E402

SR = 44100
CARRIER_HZ = 180.0
RMS_TARGET_DB = -15.0
PEAK_CAP_DB = -2.0


def verdict(cond):
    return "PASS" if cond else "FAIL"


def render_wav(path, env_latch):
    """env_latch: envelope on the 10 ms latch grid, 0..1-ish.
    Amplitude-modulates the declared 180 Hz carrier; common time
    origin (latch 0 = audio 0). RMS-normalized to -15 dBFS, peaks
    capped at -2 dBFS, 10 ms raised fades."""
    n_out = int(SR * art.T_END)
    t_audio = np.arange(n_out) / SR
    env = np.interp(t_audio, np.arange(len(env_latch)) * art.LATCH_S,
                    env_latch)
    y = env * np.sin(2 * np.pi * CARRIER_HZ * t_audio)
    rms = np.sqrt(np.mean(y ** 2))
    y = y * (10 ** (RMS_TARGET_DB / 20) / rms)
    peak = np.max(np.abs(y))
    cap = 10 ** (PEAK_CAP_DB / 20)
    capped = bool(peak > cap)
    if capped:
        y = y * (cap / peak)
    n_fade = int(0.010 * SR)
    fade = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n_fade))
    y[:n_fade] *= fade
    y[-n_fade:] *= fade[::-1]
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype(np.int16).tobytes())
    return capped


def readback(path):
    """Read the written file back; report what is actually in it."""
    with wave.open(path, "rb") as w:
        sr, n = w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float) / 32768
    peak_db = 20 * np.log10(np.max(np.abs(x)))
    rms_db = 20 * np.log10(np.sqrt(np.mean(x ** 2)))
    above = np.where(np.abs(x) > 10 ** (-40 / 20))[0]
    onset = float(above[0] / sr) if len(above) else None
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    freqs = np.fft.rfftfreq(len(x), 1 / sr)
    centroid = float((freqs * spec).sum() / spec.sum())
    carrier = float(freqs[np.argmax(spec)])
    above50 = float(spec[freqs > 50].sum() / spec.sum())
    env = art.smooth_centred(np.abs(x), int(0.05 * sr))
    e = env ** 2
    t5 = float(np.searchsorted(np.cumsum(e) / e.sum(), 0.05) / sr)
    t50 = float(np.searchsorted(np.cumsum(e) / e.sum(), 0.50) / sr)
    return dict(peak_dbfs=round(peak_db, 2), rms_dbfs=round(rms_db, 2),
                onset_s=round(onset, 3) if onset is not None else None,
                centroid_hz=round(centroid, 1), carrier_hz=round(carrier, 1),
                energy_above_50hz=round(above50, 4),
                t5_energy_s=round(t5, 3), t50_energy_s=round(t50, 3),
                duration_s=round(n / sr, 2))


def main():
    cut = art.load_cut()
    print(f"EXECUTED mouth_rows={cut['n_mouth_rows']} "
          f"frontal_frames={cut['n_frontal']} ac_rows={cut['n_ac_rows']}")

    # ---- B1 ----
    b1 = art.b1_readings(cut)
    print(f"EXECUTED onsets_found={len(b1['onsets'])} "
          f"decision_times={b1['n_decision']} used={b1['n_used']} "
          f"refused={b1['n_refused']} positives={b1['n_positive']} "
          f"permutations={b1['n_perms']}")
    print(f"B1 thresholds T_hi={b1['t_hi']:.4f} T_lo={b1['t_lo']:.4f} "
          f"onsets={[round(o,2) for o in b1['onsets']]}")
    def fmt(x):
        return f"{x:.4f}" if x is not None else "NO-READING"
    print(f"B1 AUC_ap={fmt(b1['auc_ap'])} AUC_rms={fmt(b1['auc_rms'])} "
          f"null_p95={fmt(b1['null_p95'])} null_mean={fmt(b1['null_mean'])} "
          f"AUC_voice_secondary={fmt(b1['auc_voice'])}")
    if (len(b1["onsets"]) < 8 or b1["n_positive"] < 8
            or b1["auc_ap"] is None or b1["null_p95"] is None):
        b1a = b1b = "THETA-vacuous"
    else:
        b1a = verdict(b1["auc_ap"] > b1["null_p95"] and b1["auc_ap"] >= 0.60)
        b1b = verdict(b1["auc_ap"] > b1["auc_rms"] + 0.05)
    b1_verdict = "PASS" if (b1a == "PASS" and b1b == "PASS") else (
        "THETA-vacuous" if "THETA-vacuous" in (b1a, b1b) else "FAIL")
    print(f"B1a (beats shuffle null p95 and >=0.60): {b1a}")
    margin = (b1["auc_ap"] - b1["auc_rms"]
              if b1["auc_ap"] is not None and b1["auc_rms"] is not None
              else None)
    print(f"B1b (beats RMS-at-t by >0.05): {b1b}  margin={fmt(margin)}")
    print(f"B1 VERDICT (conjunctive): {b1_verdict}")

    # ---- B2 / B3 ----
    med = art.medium_readings(cut)
    tw = med["twins"]
    for name in ("free", "loaded", "ventoff"):
        t = tw[name]
        print(f"EXECUTED twin={name} latches={t['latches']} "
              f"lag={t['lag']} corr={t['corr']:.4f} smear={t['smear']:.4f} "
              f"h_probe_mean={t['h_probe_mean']:.4f} h_probe_max={t['h_probe_max']:.4f}")
    lag_diff = tw["loaded"]["lag"] - tw["free"]["lag"]
    smear_ratio = tw["loaded"]["smear"] / tw["free"]["smear"]
    if tw["loaded"]["h_probe_mean"] <= 0.05:
        b2a = b2b = b2c = "THETA-vacuous"
    else:
        b2a = verdict(lag_diff >= 15)
        b2b = verdict(smear_ratio <= 0.85)
        b2c = verdict(tw["free"]["corr"] >= 0.90 and
                      50 <= tw["free"]["lag"] <= 300)
    b2_verdict = "PASS" if all(v == "PASS" for v in (b2a, b2b, b2c)) else (
        "THETA-vacuous" if "THETA-vacuous" in (b2a, b2b, b2c) else "FAIL")
    print(f"B2a lag_diff={lag_diff} latches (bar >=15): {b2a}")
    print(f"B2b smear_ratio={smear_ratio:.4f} (bar <=0.85): {b2b}")
    print(f"B2c free_corr={tw['free']['corr']:.4f} free_lag={tw['free']['lag']}: {b2c}")
    print(f"B2 VERDICT (conjunctive): {b2_verdict}")

    ps, pb, pr = med["plant_sample"], med["plant_block"], med["plant_rms"]
    print(f"P-shuffle-sample lag={ps['lag']} peak_corr={ps['corr']:.4f} "
          f"flips={ps['corr'] < 0.30} (bar: peak_corr < 0.30)")
    print(f"P-shuffle-block lag={pb['lag']} peak_corr={pb['corr']:.4f} "
          f"(priced: medium-intrinsic lag expected to persist)")
    print(f"P-rms-drive lag={pr['lag']} corr={pr['corr']:.4f} "
          f"smear={pr['smear']:.4f} h_mean={pr['h_probe_mean']:.4f} "
          f"lag_diff_vs_aperture={pr['lag'] - tw['loaded']['lag']}")
    print(f"P-ventoff lag={tw['ventoff']['lag']} smear={tw['ventoff']['smear']:.4f} "
          f"h_max={tw['ventoff']['h_probe_max']:.3f} "
          f"vs vented lag={tw['loaded']['lag']} smear={tw['loaded']['smear']:.4f}")

    # ---- renders ----
    ap = med["ap_base"]
    ap_env = art.smooth_centred(ap, 3)
    p99 = np.percentile(ap_env, 99)
    ap_env01 = np.clip(ap_env / p99, 0, 1)
    envs = {"direct": ap_env01,
            "free": tw["free"]["env"] / np.percentile(tw["free"]["env"], 99),
            "loaded": tw["loaded"]["env"] / np.percentile(tw["loaded"]["env"], 99)}
    names = {"direct": "articulation_direct.wav",
             "free": "articulation_loadfree.wav",
             "loaded": "articulation_loaded.wav"}
    readbacks = {}
    for key, env in envs.items():
        path = os.path.join(HERE, names[key])
        capped = render_wav(path, np.clip(env, 0, 1))
        rb = readback(path)
        rb["peak_cap_bound"] = capped
        readbacks[key] = rb
        print(f"WAV {names[key]} capped={capped} {rb}")
    audio_bar = all(rb["energy_above_50hz"] >= 0.99 and
                    rb["peak_dbfs"] <= -2.0 for rb in readbacks.values())
    print(f"AUDIO hygiene (>=0.99 energy >50Hz, peak<=-2dBFS): {verdict(audio_bar)}")

    # ---- plots ----
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    shots = os.path.join(HERE, "shots")
    os.makedirs(shots, exist_ok=True)
    t_latch = np.arange(art.N_LATCH) * art.LATCH_S
    fig, axes = plt.subplots(3, 1, figsize=(12, 8), sharex=True)
    axes[0].plot(t_latch, ap, lw=0.8, label="aperture_norm (frontal interp)")
    axes[0].plot(cut["at"], cut["rms"], lw=0.6, label="acoustic RMS (10ms)")
    for o in b1["onsets"]:
        axes[0].axvline(o, color="r", lw=0.5, alpha=0.5)
    axes[0].set_ylabel("aperture / RMS")
    axes[0].legend(loc="upper right", fontsize=8)
    axes[0].set_title("Articulation Load — aperture, acoustics (red: sealed onsets), medium envelopes")
    axes[1].plot(t_latch, art.envelope(med["drive"]), lw=0.8, label="drive envelope")
    axes[1].plot(t_latch, tw["free"]["env"], lw=0.8,
                 label=f"load-free probe env (lag {tw['free']['lag']})")
    axes[1].plot(t_latch, tw["loaded"]["env"], lw=0.8,
                 label=f"loaded probe env (lag {tw['loaded']['lag']})")
    axes[1].set_ylabel("envelope")
    axes[1].legend(loc="upper right", fontsize=8)
    axes[2].plot(t_latch, tw["loaded"]["env"] / np.percentile(tw["loaded"]["env"], 99),
                 lw=0.8, label="loaded render env (normalized)")
    axes[2].plot(t_latch, tw["free"]["env"] / np.percentile(tw["free"]["env"], 99),
                 lw=0.8, label="load-free render env (normalized)")
    axes[2].plot(t_latch, ap_env01, lw=0.8, label="direct render env")
    axes[2].set_ylabel("render env")
    axes[2].set_xlabel("time (s)")
    axes[2].legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(shots, "envelopes.png"), dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    lags = np.array(b1["lags_ms"])
    ax.fill_between(lags, b1["band_lo"], b1["band_hi"], alpha=0.3,
                    label="block-shuffle null band (5–95%)")
    ax.plot(lags, b1["curve"], "o-", label="AUC aperture-opening -> onset")
    ax.axhline(0.5, color="k", lw=0.7)
    ax.axvspan(200, 300, color="g", alpha=0.12, label="sealed bar window")
    ax.set_xlabel("lag (ms): aperture at t predicts onset in (t+lag, t+lag+100ms]")
    ax.set_ylabel("AUC")
    ax.set_title("B1 lag curve (bar reads the sealed +200..+300 ms window only)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(shots, "b1_lag.png"), dpi=120)
    plt.close(fig)
    print("PLOTS shots/envelopes.png shots/b1_lag.png")

    # ---- results.json ----
    results = dict(
        seal_commit="357ca5f",
        executed=dict(mouth_rows=cut["n_mouth_rows"],
                      frontal_frames=cut["n_frontal"],
                      ac_rows=cut["n_ac_rows"],
                      onsets_found=len(b1["onsets"]),
                      decision_times=b1["n_decision"], used=b1["n_used"],
                      refused=b1["n_refused"], positives=b1["n_positive"],
                      permutations=b1["n_perms"],
                      latches_per_twin=tw["loaded"]["latches"]),
        b1=dict(onsets=[round(o, 3) for o in b1["onsets"]],
                t_hi=b1["t_hi"], t_lo=b1["t_lo"],
                auc_ap=b1["auc_ap"], auc_rms=b1["auc_rms"],
                auc_voice_secondary=b1["auc_voice"],
                null_p95=b1["null_p95"], null_mean=b1["null_mean"],
                b1a=b1a, b1b=b1b, verdict=b1_verdict,
                lags_ms=b1["lags_ms"], curve=b1["curve"],
                band_lo=b1["band_lo"], band_hi=b1["band_hi"]),
        b2=dict(lag_free=tw["free"]["lag"], lag_loaded=tw["loaded"]["lag"],
                lag_diff=lag_diff, corr_free=tw["free"]["corr"],
                corr_loaded=tw["loaded"]["corr"],
                smear_free=tw["free"]["smear"],
                smear_loaded=tw["loaded"]["smear"],
                smear_ratio=smear_ratio,
                h_probe_mean_loaded=tw["loaded"]["h_probe_mean"],
                h_probe_max_loaded=tw["loaded"]["h_probe_max"],
                b2a=b2a, b2b=b2b, b2c=b2c, verdict=b2_verdict),
        b3=dict(plant_sample=ps, plant_block=pb, plant_rms=pr,
                ventoff=dict(lag=tw["ventoff"]["lag"],
                             smear=tw["ventoff"]["smear"],
                             corr=tw["ventoff"]["corr"],
                             h_probe_mean=tw["ventoff"]["h_probe_mean"],
                             h_probe_max=tw["ventoff"]["h_probe_max"])),
        wavs=readbacks, audio_hygiene=verdict(audio_bar))
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=2, default=float)
    print("WROTE results.json")
    print(f"SUMMARY B1={b1_verdict} B2={b2_verdict} AUDIO={verdict(audio_bar)}")


if __name__ == "__main__":
    main()
