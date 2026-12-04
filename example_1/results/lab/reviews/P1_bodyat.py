"""Area and mass of the calcified body at a given place, without the paint: in a box of half-width h around (cy,cx),
background = median of the box border band (4 px), top = 99.5th percentile; body = pixels above background + half
(top - background), connected components of >= 4 px; mass = sum (I - background) * px^2, area in mm2.
python reviews/P1_bodyat.py w34:MLO_recent:2919:1594:40 ..."""
import sys, json, numpy as np, scipy.ndimage as ndi
for spec in sys.argv[1:]:
    w,im,cy,cx,h=spec.split(':'); cy,cx,h=int(cy),int(cx),int(h)
    I=np.asarray(np.load(f'data/{w}/{im}.npy',mmap_mode='r')[cy-h:cy+h,cx-h:cx+h],float); px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    b=np.ones_like(I,bool); b[4:-4,4:-4]=False; bg=np.median(I[b]); top=np.percentile(I,99.5)
    body=I>bg+0.5*(top-bg); lab,n=ndi.label(body); ar=ndi.sum(body,lab,range(1,n+1)); keep=np.isin(lab,1+np.flatnonzero(ar>=4))
    print(f"{spec:32s} bg {bg:6.0f} top {top:6.0f} | pieces {int((ar>=4).sum())} | area {keep.sum()*px*px:5.2f} mm2 | mass {(I[keep]-bg).sum()*px*px:8.1f} | extent {np.ptp(np.nonzero(keep)[0])*px if keep.any() else 0:4.1f} x {np.ptp(np.nonzero(keep)[1])*px if keep.any() else 0:4.1f} mm")
