"""Mouth tracking v2: YuNet face+landmarks (mouth corners direct) + profile aperture.
30fps 0-25s, 360x640. Aperture = FWHM (px) of vertical mouthness profile between
mouth corners; width = corner distance. Validated vs visual-grounding anchors."""
import cv2, numpy as np, pathlib, csv

P = pathlib.Path(__file__).parent
FR = P/".scratch/frames30"
det = cv2.FaceDetectorYN_create(str(P/"yunet.onnx"), "", (360,640))
files = sorted(FR.glob("f_*.jpg"))
rows = []; last = None
def fwhm(prof):
    if len(prof)==0 or prof.max()<=0: return 0.0,-1
    pk=int(np.argmax(prof)); half=prof[pk]*0.5; lo=pk
    while lo>0 and prof[lo-1]>half: lo-=1
    hi=pk
    while hi<len(prof)-1 and prof[hi+1]>half: hi+=1
    return float(hi-lo+1), pk

for i, fp in enumerate(files):
    t = i/30.0
    im = cv2.imread(str(fp))
    if im is None: continue
    det.setInputSize((im.shape[1], im.shape[0]))
    _, faces = det.detect(im)
    if faces is not None and len(faces):
        f = max(faces, key=lambda r: r[2]*r[3]); last=f
    elif last is not None:
        f = last
    else:
        rows.append([t,0,0,0,0,0,0,0]); continue
    x,y,w,h = f[0],f[1],f[2],f[3]
    # landmarks: 4,5 r-eye; 6,7 l-eye; 8,9 nose; 10,11 mouth-r; 12,13 mouth-l (image coords)
    mrx,mry = f[10],f[11]; mlx,mly = f[12],f[13]
    mouth_w = abs(mlx-mrx); mcx=(mlx+mrx)/2; mcy=(mly+mry)/2
    # ROI around mouth: width 1.6x mouth_w, height +-0.55*mouth_w
    x0=int(max(0,mcx-0.8*mouth_w)); x1=int(min(im.shape[1],mcx+0.8*mouth_w))
    y0=int(max(0,mcy-0.55*mouth_w)); y1=int(min(im.shape[0],mcy+0.55*mouth_w))
    roi = im[y0:y1, x0:x1].astype(float)
    b,g,r = roi[:,:,0],roi[:,:,1],roi[:,:,2]
    dark = 255-roi.mean(axis=2); red = r-0.5*(g+b)
    mouthness = dark*0.6 + np.clip(red,0,None)*1.2
    base = np.median(mouthness[:max(2,mouthness.shape[0]//6),:])
    m = np.clip(mouthness-base,0,None)
    cw=m.shape[1]; c0,c1=cw//4,3*cw//4
    vprof = np.convolve(m[:,c0:c1].mean(axis=1), np.ones(3)/3, mode='same')
    ap_px, pk = fwhm(vprof)
    rows.append([t, ap_px/w, mouth_w/w, ap_px, mouth_w, w, mcx, mcy])
    if i%150==0: print(f"{t:.1f}s face_w={w:.0f} mouth_w={mouth_w:.0f}px ap={ap_px:.0f}px")

with open(P/"mouth.csv","w",newline="") as fh:
    wr=csv.writer(fh); wr.writerow(["t_s","aperture_norm","width_norm","aperture_px","mouth_width_px","face_w_px","mouth_cx","mouth_cy"])
    for r in rows: wr.writerow([f"{r[0]:.3f}",f"{r[1]:.4f}",f"{r[2]:.4f}",f"{r[3]:.1f}",f"{r[4]:.1f}",f"{r[5]:.1f}",f"{r[6]:.1f}",f"{r[7]:.1f}"])
ap=np.array([r[1] for r in rows]); wd=np.array([r[2] for r in rows]); ok=ap>0
print(f"frames={len(rows)} tracked={ok.sum()} ap_norm med={np.median(ap[ok]):.3f} p5={np.percentile(ap[ok],5):.3f} p95={np.percentile(ap[ok],95):.3f}")
print(f"width_norm med={np.median(wd[ok]):.3f} p5={np.percentile(wd[ok],5):.3f} p95={np.percentile(wd[ok],95):.3f}")
anchors = {0.0:(23.0,55.4), 3.9:(23.0,48.6), 5.0:(26.2,57.6), 7.9:(20.5,54.7), 11.9:(16.0,46.8), 15.9:(19.8,44.3), 19.9:(19.2,50.4)}
print("validation vs grounding (profile_ap_px / grounding lip-gap px ; yunet_w / grounding_w):")
for ta,(gap,mw) in anchors.items():
    j=int(round(ta*30)); print(f" t={ta}: ap {rows[j][3]:.0f} vs {gap} ; w {rows[j][4]:.0f} vs {mw}")
