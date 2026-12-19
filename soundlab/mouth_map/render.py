import numpy as np, json, csv, pathlib, wave
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
P = pathlib.Path(__file__).parent
d = np.load(P/"aligned.npz"); g=d['grid']; AP=d['AP']; RMS=d['RMS']; F0=d['F0']; CEN=d['CEN']; WD=d['WD']
tr = json.load(open(P/"transcript.json"))
w = wave.open(str(P/"audio_16k.wav")); sr=w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
tx = np.arange(len(x))/sr
def smooth(v,k): return np.convolve(v,np.ones(k)/k,mode='same')

# (a) multi-panel aligned plot
fig, axes = plt.subplots(4,1,figsize=(14,8),sharex=True)
m = tx<=22.5
axes[0].plot(tx[m], x[m], lw=0.3, color='0.6'); axes[0].plot(g, smooth(RMS,11), color='tab:blue', lw=1.2, label='RMS (110ms)')
axes[0].set_ylabel("waveform/RMS"); axes[0].legend(loc='upper right'); axes[0].set_title("James talking — sound and mouth on one timeline (face segment 0-22.5s)")
f0p = np.where(F0>0, F0, np.nan)
axes[1].plot(g, f0p, '.', ms=2, color='tab:purple'); axes[1].set_ylabel("F0 (Hz)"); axes[1].set_ylim(60,320)
axes[2].plot(g, smooth(AP,11), color='tab:red', lw=1.4, label='mouth aperture (norm)')
axes[2].plot(g, smooth(WD,11), color='tab:orange', lw=1.0, label='mouth width (norm)')
axes[2].set_ylabel("mouth"); axes[2].legend(loc='upper right')
axes[3].set_ylim(0,1); axes[3].set_yticks([]); axes[3].set_ylabel("words"); axes[3].set_xlabel("time (s)")
for s in tr['segments']:
    for wd_ in s['words']:
        if wd_['start']>22.5: continue
        axes[3].axvspan(wd_['start'], wd_['end'], ymin=0.35, ymax=0.65, color='tab:green', alpha=0.25)
        axes[3].text((wd_['start']+wd_['end'])/2, 0.5, wd_['word'].strip(), ha='center', va='center', fontsize=6, rotation=90)
axes[3].set_xlim(0,22.5)
plt.tight_layout(); plt.savefig(P/"shots/aligned_panels.png", dpi=120); plt.close()

# (b) aperture vs RMS scatter (210ms smoothed), lag annotation
fig, ax = plt.subplots(figsize=(7,5.5))
a_s, r_s = smooth(AP,21), smooth(RMS,21)
ax.scatter(a_s, r_s, s=3, alpha=0.35)
ax.set_xlabel("mouth aperture (norm, 210ms smooth)"); ax.set_ylabel("RMS (210ms smooth)")
ax.set_title("Aperture vs loudness: r=0.157 at +10ms lag (weak; within permutation null)\nMouth leads sound ~250ms on viseme contrast (coarticulation), not on loudness")
plt.tight_layout(); plt.savefig(P/"shots/aperture_rms_scatter.png", dpi=120); plt.close()

# (c) mouth crops strip: closure (bilabial), open vowel, wide vowel, pause
rows=list(csv.DictReader(open(P/"mouth.csv")))
tm=np.array([float(r['t_s']) for r in rows]); app=np.array([float(r['aperture_px']) for r in rows]); mw=np.array([float(r['mouth_width_px']) for r in rows]); fr=np.array([int(r['frontal']) for r in rows])
ratio=np.where(fr>0, app/np.maximum(mw,1), np.nan)
def frame_at(t): return int(round(t*30))+1
def crop_at(t):
    # need mouth cx/cy: recompute from YuNet landmarks stored? use mouth.csv v2 cols absent in v3; use fixed search: read frame, crop centre-lower face via stored ratio frame index and face_w
    i=int(round(t*30)); im=Image.open(P/f".scratch/frames30/f_{i+1:04d}.jpg")
    return im, i
# get cx/cy via quick YuNet pass on chosen frames
import cv2
det=cv2.FaceDetectorYN_create(str(P/"yunet.onnx"),"",(360,640))
def mouth_crop(t):
    i=int(round(t*30)); im=cv2.imread(str(P/f".scratch/frames30/f_{i+1:04d}.jpg"))
    det.setInputSize((360,640)); _,faces=det.detect(im); f=faces[0]
    mcx=(f[10]+f[12])/2; mcy=(f[11]+f[13])/2
    x0=int(max(0,mcx-55)); y0=int(max(0,mcy-40))
    c=im[y0:y0+80, x0:x0+110]
    return Image.fromarray(cv2.cvtColor(c, cv2.COLOR_BGR2RGB)).resize((220,160))
# choose moments: bilabial 'by' 3.88 (closure ~3.7 with lead), open 'mathematics' 2.6, 'category' ~5.2, pause 7.3
moments=[(3.67,"near-closure: /b/ in 'by'\n(aperture min, leads sound)"),(2.77,"near-closure: /m/ in\n'mathematics'"),(5.3,"open vowel\n('category')"),(7.3,"pause: mouth already\nopening for next phrase"),(19.8,"wide aperture\n(late face segment)"),(12.93,"near-closure: /p/ in\n'probably'")]
strip=Image.new("RGB",(220*3,190*2),(255,255,255)); dr=ImageDraw.Draw(strip)
for k,(t,label) in enumerate(moments):
    c=mouth_crop(t); X=(k%3)*220; Y=(k//3)*190
    strip.paste(c,(X,Y)); dr.text((X+6,Y+163), f"t={t}s {label}", fill=(0,0,0))
strip.save(P/"shots/mouth_crops.png")
print("renders done")
