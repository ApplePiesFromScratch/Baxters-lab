"""Mouth tracking v3: YuNet landmarks + deviation-from-skin aperture profile.
Deviation counts dark interior AND bright teeth (v2 FWHM failed on teeth).
Frontal gate: |nose_x - mouth_cx| < 0.25*mouth_w and detection score>0.85.
Analysis segment 0-22.5s (head turns to whiteboard after ~23s)."""
import cv2, numpy as np, pathlib, csv
P = pathlib.Path(__file__).parent; FR = P/".scratch/frames30"
det = cv2.FaceDetectorYN_create(str(P/"yunet.onnx"), "", (360,640))
files = sorted(FR.glob("f_*.jpg")); rows=[]; last=None
def extent(prof, frac=0.35, floor=0.12):
    # hysteresis: core above frac*peak, bridge valleys above floor*peak
    # (teeth valley between lip peaks must not split the mouth band)
    if len(prof)==0 or prof.max()<=0: return 0.0,-1
    pk=int(np.argmax(prof)); thr=prof[pk]*frac; fl=prof[pk]*floor; lo=pk
    while lo>0 and prof[lo-1]>fl: lo-=1
    hi=pk
    while hi<len(prof)-1 and prof[hi+1]>fl: hi+=1
    # trim edges back to core threshold crossings
    while lo<pk and prof[lo]<thr: lo+=1
    while hi>pk and prof[hi]<thr: hi-=1
    return float(hi-lo+1), pk
for i, fp in enumerate(files):
    t=i/30.0
    if t>22.5: break
    im=cv2.imread(str(fp))
    if im is None: continue
    det.setInputSize((im.shape[1],im.shape[0])); _, faces = det.detect(im)
    frontal=0
    if faces is not None and len(faces):
        f=max(faces,key=lambda r:r[2]*r[3]); last=f
        mrx,mry,mlx,mly,nx = f[10],f[11],f[12],f[13],f[8]
        mouth_w=abs(mlx-mrx); mcx=(mlx+mrx)/2
        frontal = 1 if (abs(nx-mcx)<0.25*mouth_w and f[14]>0.85) else 0
    elif last is not None:
        f=last
    else:
        rows.append([t,0,0,0,0,0,0]); continue
    x,y,w,h=f[0],f[1],f[2],f[3]
    mrx,mry,mlx,mly=f[10],f[11],f[12],f[13]
    mouth_w=abs(mlx-mrx); mcx=(mlx+mrx)/2; mcy=(mly+mry)/2
    x0=int(max(0,mcx-0.85*mouth_w)); x1=int(min(im.shape[1],mcx+0.85*mouth_w))
    y0=int(max(0,mcy-0.6*mouth_w)); y1=int(min(im.shape[0],mcy+0.6*mouth_w))
    roi=im[y0:y1,x0:x1].astype(float)
    b,g,r=roi[:,:,0],roi[:,:,1],roi[:,:,2]; gray=roi.mean(axis=2)
    # skin baseline from ROI top strip
    base_gray=np.median(gray[:max(2,gray.shape[0]//6),:])
    dev=np.abs(gray-base_gray) + np.clip(r-0.5*(g+b),0,None)*1.5
    dev=np.clip(dev-np.median(dev[:max(2,dev.shape[0]//6),:]),0,None)
    cw=dev.shape[1]; c0,c1=cw//4,3*cw//4
    vprof=np.convolve(dev[:,c0:c1].mean(axis=1),np.ones(3)/3,mode='same')
    ap_px,pk=extent(vprof)
    rows.append([t, ap_px/w if frontal else 0, mouth_w/w, ap_px, mouth_w, w, frontal])
with open(P/"mouth.csv","w",newline="") as fh:
    wr=csv.writer(fh); wr.writerow(["t_s","aperture_norm","width_norm","aperture_px","mouth_width_px","face_w_px","frontal"])
    for r in rows: wr.writerow([f"{r[0]:.3f}",f"{r[1]:.4f}",f"{r[2]:.4f}",f"{r[3]:.1f}",f"{r[4]:.1f}",f"{r[5]:.1f}",r[6]])
ap=np.array([r[3] for r in rows]); fr=np.array([r[6] for r in rows])
print(f"frames={len(rows)} frontal={fr.sum()} ap_px frontal: med={np.median(ap[fr>0]):.0f} p5={np.percentile(ap[fr>0],5):.0f} p95={np.percentile(ap[fr>0],95):.0f}")
anchors={0.0:23.0,3.9:23.0,5.0:26.2,7.9:20.5,11.9:16.0,15.9:19.8,19.9:19.2}
for ta,gap in anchors.items():
    j=int(round(ta*30)); print(f" t={ta}: ap {rows[j][3]:.0f}px vs grounding gap {gap}px")
