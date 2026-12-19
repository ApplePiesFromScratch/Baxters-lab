"""Mouth aperture/width tracking: skin-blob face ROI + lip/dark segmentation.
Frames: /tmp/mouth_map/frames/f_%04d.jpg at 10fps, 360x640. Face frontal ~0-24.5s.
Aperture = vertical extent (px) of lip+interior mask in central band / face width.
Width = horizontal extent / face width. Honest proxy, validated on crops."""
import numpy as np, pathlib, csv
from PIL import Image
from scipy import ndimage

FR = pathlib.Path("/tmp/mouth_map/frames")
OUT = pathlib.Path(__file__).parent
files = sorted(FR.glob("f_*.jpg"))
rows = []
prev_bbox = None
for i, fp in enumerate(files):
    t = i/10.0
    im = np.asarray(Image.open(fp).convert("RGB")).astype(int)
    H, W, _ = im.shape
    R, G, B = im[:,:,0], im[:,:,1], im[:,:,2]
    # skin mask (simple rule, daylight indoor)
    skin = (R>95)&(G>40)&(B>20)&(R>G)&(R>B)&((R-G)>15)&(np.abs(R-G)<90)
    skin[:int(H*0.05),:] = False
    lab, n = ndimage.label(skin)
    bbox = None
    if n:
        sizes = ndimage.sum_labels(skin, lab, range(1,n+1))
        k = int(np.argmax(sizes))+1
        if sizes[k-1] > 1500:
            ys, xs = np.where(lab==k)
            bbox = (xs.min(), ys.min(), xs.max(), ys.max())
    if bbox is None:
        rows.append([t,0,0,0,0,0,0]); continue
    x0,y0,x1,y1 = bbox
    fw, fh = x1-x0, y1-y0
    # sanity: face should be big & roughly central in frontal segment
    if fw < 80 or fh < 100:
        rows.append([t,0,0,0,x0,y0,fw]); continue
    prev_bbox = bbox
    # mouth ROI: skin blob includes neck/chest, so estimate face height from width
    fh_est = fw*1.35
    mx0, mx1 = int(x0+0.25*fw), int(x0+0.75*fw)
    my0, my1 = int(y0+0.52*fh_est), int(y0+0.78*fh_est)
    roi = im[my0:my1, mx0:mx1]
    r,g,b = roi[:,:,0], roi[:,:,1], roi[:,:,2]
    lip = ((r-g)>18) & ((r-b)>12) & (r>70)          # redder than skin
    dark = (r<70)&(g<60)&(b<60)                       # mouth interior shadow
    mask = lip | dark  # teeth dropped: robe knit is bright grey and poisoned v1
    # clean: keep components near ROI centre column band
    mask = ndimage.binary_opening(mask, np.ones((2,2)))
    lab2, n2 = ndimage.label(mask)
    ap_px = wd_px = 0; cy = 0
    if n2:
        sizes2 = ndimage.sum_labels(mask, lab2, range(1,n2+1))
        # choose component(s): largest + any overlapping its rows (upper+lower lip)
        k2 = int(np.argmax(sizes2))+1
        ys2, xs2 = np.where(lab2==k2)
        keep = lab2==k2
        rmin, rmax = ys2.min(), ys2.max()
        for kk in range(1,n2+1):
            if kk==k2 or sizes2[kk-1]<8: continue
            yk, xk = np.where(lab2==kk)
            if yk.min() < rmax+6 and yk.max() > rmin-6:  # vertically adjacent: same mouth
                keep |= lab2==kk
        ys3, xs3 = np.where(keep)
        ap_px = int(ys3.max()-ys3.min()+1); wd_px = int(xs3.max()-xs3.min()+1)
        cy = int(ys3.mean())
    rows.append([t, ap_px/fw, wd_px/fw, ap_px, x0, y0, fw])
    if i % 100 == 0: print(f"{t:.1f}s ap={ap_px} wd={wd_px} fw={fw}")

with open(OUT/"mouth.csv","w",newline="") as f:
    wr=csv.writer(f); wr.writerow(["t_s","aperture_norm","width_norm","aperture_px","face_x0","face_y0","face_w"])
    for r in rows: wr.writerow([f"{r[0]:.1f}",f"{r[1]:.4f}",f"{r[2]:.4f}",r[3],r[4],r[5],r[6]])
ap = np.array([r[1] for r in rows]); tt=np.array([r[0] for r in rows])
face = ap>0
print(f"frames={len(rows)} tracked={face.sum()} last_tracked_t={tt[face].max() if face.any() else None}")
print(f"aperture_norm: median={np.median(ap[face]):.3f} p90={np.percentile(ap[face],90):.3f} max={ap.max():.3f}")
