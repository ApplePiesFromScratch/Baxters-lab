"""Audible-artifact renders for Differential Sound (fixed 2026-12-17).

Diagnosis of the first renders (James's listening: s1_packet_loaded
silent-then-burst; the rest very quiet):
  1. Latch time has no intrinsic Hz. The first write_wav mapped
     1600 latches -> 2.0 s at 8 kHz, placing every carrier at
     7-13 Hz (100% of spectral energy below 50 Hz) -- infrasonic,
     essentially inaudible on a phone speaker. Digital peaks were
     already -1.94 dBFS; the quiet was a pitch-mapping failure,
     not a gain failure.
  2. The packet window started at drive time with the probe 340
     cells away, so travel time ate most of the file: fresh onset
     at 0.95 s, loaded onset at 1.39 s of a 2.0 s file (loaded
     centroid 1.62 s). Genuine late arrival in-window, not
     truncation (energy in last 100 latches ~ 0) and not a
     scaling bug.

Fix (render hygiene only; no S1-S5 verdict changes):
  - Sample rate 44100 Hz, 16-bit PCM mono.
  - S1 pair: probe series simulated over 4000 latches (full
    capture). Envelope (Hilbert magnitude) and unwrapped phase
    resampled at 55 samples/latch; phase scaled by K so the
    carrier sits at 220 Hz (relative frequency structure and all
    latch-timing ratios preserved; carrier transposed because
    latch time carries no intrinsic Hz). COMMON time origin for
    the pair: fresh 5%-energy point at 0.30 s, so the loaded
    packet's extra ~0.36 s travel delay stays audible instead of
    being centred away. File length 1.6 s each.
  - S3 pair: long steady-state simulation (106000 latches, take
    from latch 8000), plain resampling at 1.35 samples/latch,
    putting the drive fundamental at ~183 Hz with harmonic
    ratios untouched. File length 3.0 s each. Both files pass a
    zero-phase 40 Hz high-pass (2nd-order Butterworth, same
    filter both): the cascade probe series carries 53% of its
    energy as 0-30 Hz baseline wander (slow load-driven drift,
    inaudible and RMS-inflating); the clean tone has 99.9% of
    energy above 120 Hz, so the filter removes the inaudible
    baseband without touching carrier or harmonics.
  - Levels: RMS-normalized to -15 dBFS over the full file (same
    duration within each pair, so loudness is comparable and
    envelope/timbre differences are what differ); peaks verified
    <= -1 dBFS. 10 ms raised fades at both ends.
"""
import os, sys, wave
import numpy as np
from scipy.signal import hilbert, butter, sosfiltfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsound import Medium1D, packet_signal

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
RMS_TARGET_DB = -15.0


def write_wav16(path, x, sr=SR):
    x = np.asarray(x, dtype=float)
    rms = np.sqrt(np.mean(x ** 2))
    x = x * (10 ** (RMS_TARGET_DB / 20.0) / rms)
    peak = np.max(np.abs(x))
    if peak > 10 ** (-1.0 / 20.0):
        x = x * (10 ** (-1.0 / 20.0) / peak)
    n_fade = int(0.010 * sr)
    fade = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n_fade))
    x[:n_fade] *= fade
    x[-n_fade:] *= fade[::-1]
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    return x


# ---------------- S1 packets ----------------
def packet_probe(preload, T=4000, probe=340):
    m = Medium1D(500, vent=0.05, leak=0.002)
    om = 2 * np.pi / 25 * 0.447
    if preload:
        for i in range(6000):
            m.step(drive=np.sin(om * i), damp_ends=40)
        m.v[:] = 0; m.r[:] = 0
    t = np.arange(T, dtype=float)
    sig, tc = packet_signal(t, 25)
    s = np.zeros(T)
    for i in range(T):
        m.step(drive=sig[i], damp_ends=40)
        s[i] = m.v[probe]
    return s


def render_s1():
    S = 55.0                       # audio samples per latch (envelope stretch)
    dur = 1.6                      # seconds
    n_out = int(SR * dur)
    fresh = packet_probe(False)
    loaded = packet_probe(True)
    # common origin: fresh 5%-energy latch lands at 0.30 s
    e = fresh ** 2
    t5 = int(np.searchsorted(np.cumsum(e) / e.sum(), 0.05))
    latch0 = t5 - 0.30 * SR / S
    latch_axis = latch0 + np.arange(n_out) / S
    cycles_per_latch = 0.42 / 25.0
    K = 220.0 * S / (cycles_per_latch * SR)   # carrier -> 220 Hz
    out = {}
    for name, s in [("s1_packet_fresh.wav", fresh), ("s1_packet_loaded.wav", loaded)]:
        a = hilbert(s)
        env = np.abs(a)
        phase = np.unwrap(np.angle(a))
        la = np.arange(len(s), dtype=float)
        env_a = np.interp(latch_axis, la, env, left=0.0, right=0.0)
        ph_a = np.interp(latch_axis, la, phase, left=phase[0], right=phase[-1])
        y = env_a * np.cos(K * ph_a)
        out[name] = write_wav16(os.path.join(HERE, name), y)
    return out


# ---------------- S3 cavity tones ----------------
def render_s3():
    S = 1.35                       # audio samples per latch
    dur = 3.0
    n_out = int(SR * dur)
    need = int(n_out / S) + 2      # latches in segment
    start = 8000
    T = start + need
    out = {}
    for name, A, vent, leak in [("s3_clean_A1.wav", 1, 0.05, 0.002),
                                ("s3_cascade_A8_novent.wav", 8, 0.0, 0.0)]:
        m = Medium1D(160, vent=vent, leak=leak)
        om = 2 * np.pi / 80 * 0.447
        s = np.zeros(T)
        for i in range(T):
            m.step(drive=A * np.sin(om * i), damp_ends=20)
            s[i] = m.v[80]
        seg = s[start:start + need]
        # stationarity sanity: RMS of thirds
        thirds = [float(np.sqrt(np.mean(g ** 2))) for g in np.array_split(seg, 3)]
        print(f"{name}: segment RMS thirds {[round(v,3) for v in thirds]}")
        la = np.arange(len(seg), dtype=float)
        y = np.interp(np.arange(n_out) / S, la, seg)
        sos = butter(2, 40.0, btype="highpass", fs=SR, output="sos")
        y = sosfiltfilt(sos, y)
        out[name] = write_wav16(os.path.join(HERE, name), y)
    return out


if __name__ == "__main__":
    render_s1()
    render_s3()
    print("audio renders done")
