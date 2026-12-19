"""Align mouth (30Hz) with acoustics (100Hz); lagged correlations; viseme clusters."""
import numpy as np, csv, json, pathlib
P = pathlib.Path(__file__).parent
def load(p):
    rows=list(csv.DictReader(open(p))); return rows
ac = load(P/"acoustics.csv"); mo = load(P/"mouth.csv")
ta=np.array([float(r['t_s']) for r in ac]); rms=np.array([float(r['rms']) for r in ac])
f0=np.array([float(r['f0_hz']) for r in ac]); cen=np.array([float(r['centroid_hz']) for r in ac])
tm=np.array([float(r['t_s']) for r in mo]); ap=np.array([float(r['aperture_norm']) for r in mo]); wd=np.array([float(r['width_norm']) for r in mo])
# common grid 100Hz over face segment 0-24.5s
grid = np.arange(0.05, 22.5, 0.01)
def interp(t,x): return np.interp(grid, t, x)
AP, WD, RMS, F0, CEN = interp(tm,ap), interp(tm,wd), interp(ta,rms), interp(ta,f0), interp(ta,cen)
# smooth aperture lightly (30ms) — grid is 10ms, mouth native 33ms
def smooth(x,k=3): return np.convolve(x, np.ones(k)/k, mode='same')
APs = smooth(AP)
def lagcorr(x,y,maxlag=20):
    x=(x-x.mean())/x.std(); y=(y-y.mean())/y.std()
    out=[]
    for lag in range(-maxlag,maxlag+1):
        if lag<0: a,b=x[:lag],y[-lag:]
        elif lag>0: a,b=x[lag:],y[:-lag]
        else: a,b=x,y
        out.append((lag*10, float(np.mean(a*b))))
    return out
res={}
for name, sig in [("RMS",RMS),("F0(voiced-masked)",F0),("centroid",CEN)]:
    if name.startswith("F0"):
        m = F0>0; lc = lagcorr(APs[m], F0[m])
    else:
        lc = lagcorr(APs, sig)
    best = max(lc, key=lambda z: z[1]); res[name]={"best_lag_ms":best[0],"r":round(best[1],3),
        "r_at_0":round(dict(lc)[0],3), "curve":[(l,round(r,3)) for l,r in lc]}
    print(f"aperture vs {name}: best lag {best[0]}ms r={best[1]:.3f} (r0={dict(lc)[0]:.3f})  [lag>0: mouth leads]")
lc = lagcorr(WD, RMS); best=max(lc,key=lambda z:z[1])
res["width_vs_RMS"]={"best_lag_ms":best[0],"r":round(best[1],3)}
print(f"width vs RMS: best lag {best[0]}ms r={best[1]:.3f}")
# aperture derivative (opening velocity) vs RMS
dAP = np.gradient(APs, 0.01); lc=lagcorr(dAP,RMS); best=max(lc,key=lambda z:z[1])
res["dAperture_vs_RMS"]={"best_lag_ms":best[0],"r":round(best[1],3)}
print(f"d(aperture)/dt vs RMS: best lag {best[0]}ms r={best[1]:.3f}")
# closure events: aperture below 25th pct while RMS low->high transition (bilabial release proxy)
thr = np.percentile(APs, 25)
closures = grid[(APs<thr)]
print(f"aperture p25={thr:.3f}; closure-time fraction={np.mean(APs<thr):.2f}")
# viseme clusters: k-means-ish via quantiles on (AP, WD)
from scipy.cluster.vq import kmeans2
X = np.column_stack([(APs-APs.mean())/APs.std(), (WD-WD.mean())/WD.std()])
cent, lab = kmeans2(X, 4, seed=7, minit='++')
clusters=[]
for k in range(4):
    m = lab==k
    clusters.append({"k":k,"n":int(m.sum()),"ap_mean":round(float(APs[m].mean()),3),"wd_mean":round(float(WD[m].mean()),3),
                     "rms_mean":round(float(RMS[m].mean()),4),"f0_med":round(float(np.median(F0[m&(F0>0)])) if (m&(F0>0)).any() else 0,1),
                     "cen_med":round(float(np.median(CEN[m])),0)})
    print(clusters[-1])
json.dump({"lag_correlations":res,"clusters":clusters}, open(P/"alignment.json","w"), indent=1)
np.savez(P/"aligned.npz", grid=grid, AP=APs, WD=WD, RMS=RMS, F0=F0, CEN=CEN, lab=lab)
print("saved alignment.json + aligned.npz")
