"""Acoustics: per-10ms RMS, F0 (autocorrelation), spectral centroid from 16k mono wav."""
import numpy as np, wave, csv, pathlib
from scipy.signal import get_window

P = pathlib.Path(__file__).parent
w = wave.open(str(P/"audio_16k.wav"))
sr = w.getframerate(); n = w.getnframes()
x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float)/32768.0
print(f"sr={sr} dur={len(x)/sr:.2f}s peak={np.max(np.abs(x)):.3f} rms={np.sqrt(np.mean(x**2)):.4f}")

hop = int(sr*0.010); win = int(sr*0.032)
window = get_window('hann', win)
times, rms_s, f0_s, cent_s, zcr_s = [], [], [], [], []
for start in range(0, len(x)-win, hop):
    seg = x[start:start+win]
    t = (start+win/2)/sr
    rms = np.sqrt(np.mean(seg**2))
    # spectral centroid
    spec = np.abs(np.fft.rfft(seg*window)); freqs = np.fft.rfftfreq(win, 1/sr)
    cent = float(np.sum(freqs*spec)/(np.sum(spec)+1e-12))
    # F0 autocorr, 60-400 Hz, only if voiced-ish energy
    f0 = 0.0
    if rms > 0.01:
        s = seg - seg.mean()
        ac = np.correlate(s, s, 'full')[len(s)-1:]
        if ac[0] > 0:
            acn = ac/ac[0]
            lo, hi = int(sr/400), int(sr/60)
            seg_ac = acn[lo:hi]
            if len(seg_ac):
                k = int(np.argmax(seg_ac))
                if seg_ac[k] > 0.3:
                    # parabolic interp
                    lag = lo+k
                    if 0 < lag < len(acn)-1:
                        a,b,c = acn[lag-1], acn[lag], acn[lag+1]
                        den = a-2*b+c
                        if den < -1e-9:
                            shift = 0.5*(a-c)/den
                            lag = lag + float(np.clip(shift,-1,1))
                    f0 = sr/lag
    zcr = float(np.mean(np.abs(np.diff(np.sign(seg))))/2)
    times.append(t); rms_s.append(rms); f0_s.append(f0); cent_s.append(cent); zcr_s.append(zcr)

times=np.array(times); rms_s=np.array(rms_s); f0_s=np.array(f0_s); cent_s=np.array(cent_s)
# median-smooth F0 over voiced frames (5-pt)
f0sm = f0_s.copy()
for i in range(len(f0_s)):
    lo,hi = max(0,i-2), min(len(f0_s),i+3)
    v = f0_s[lo:hi]; v = v[v>0]
    if len(v)>=2: f0sm[i]=np.median(v)

with open(P/"acoustics.csv","w",newline="") as f:
    wr=csv.writer(f); wr.writerow(["t_s","rms","f0_hz","centroid_hz","zcr"])
    for i in range(len(times)): wr.writerow([f"{times[i]:.3f}",f"{rms_s[i]:.5f}",f"{f0sm[i]:.1f}",f"{cent_s[i]:.1f}",f"{zcr_s[i]:.4f}"])
voiced = f0sm>0
print(f"frames={len(times)} voiced%={100*voiced.mean():.1f} F0 median={np.median(f0sm[voiced]):.1f}Hz p10={np.percentile(f0sm[voiced],10):.1f} p90={np.percentile(f0sm[voiced],90):.1f}")
print(f"RMS max={rms_s.max():.3f} centroid voiced median={np.median(cent_s[voiced]):.0f}Hz")
# speech activity segments (RMS > 0.02 sustained)
act = rms_s>0.02
segs=[]; s=None
for i,a in enumerate(act):
    if a and s is None: s=i
    if not a and s is not None and i-s>5: segs.append((times[s],times[i])); s=None
    elif not a: s=None
print("speech segments:", [(round(a,1),round(b,1)) for a,b in segs])
