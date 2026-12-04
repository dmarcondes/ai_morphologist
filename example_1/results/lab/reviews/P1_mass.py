"""Is the 'mass' of a calcified body the same in the four images of a woman?  For every painted stroke of equivalent
diameter >= 0.9 mm: body = pixels of the stroke dilated by 3 px that exceed (ring median + half the difference to the
stroke's 95th percentile); ring = 6..14 px outside the dilated stroke.  mass = sum over the body of (I - ring median),
logmass = sum of ln(I / ring median); area in mm2; contrast = mass/area.  Usage: python reviews/P1_mass.py w18 w38 ..."""
import sys, json, numpy as np, scipy.ndimage as ndi
for w in sys.argv[1:]:
    for im in ['CC_recent','CC_prior','MLO_recent','MLO_prior']:
        a=np.load(f'data/{w}/{im}.npy',mmap_mode='r'); px=json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        m=np.load(f'data/{w}/{im}_target.npz')['mc_mask']; lab,n=ndi.label(m)
        if not n: continue
        ar=ndi.sum(m,lab,range(1,n+1)); sl=ndi.find_objects(lab)
        for i in np.argsort(-ar):
            d=2*np.sqrt(ar[i]/np.pi)*px
            if d<0.9: break
            s=sl[i]; y0,y1,x0,x1=max(s[0].start-20,0),s[0].stop+20,max(s[1].start-20,0),s[1].stop+20
            I=np.asarray(a[y0:y1,x0:x1],float); b=lab[y0:y1,x0:x1]==i+1; other=m[y0:y1,x0:x1]&~b
            bd=ndi.binary_dilation(b,iterations=3); ring=ndi.binary_dilation(bd,iterations=14)&~ndi.binary_dilation(bd,iterations=6)&~ndi.binary_dilation(other,iterations=3)
            if ring.sum()<20: continue
            bg=np.median(I[ring]); top=np.percentile(I[b],95); body=bd&(I>bg+0.5*(top-bg))
            mass=(I[body]-bg).sum(); lm=np.log(I[body]/bg).sum(); A=body.sum()*px*px
            cy,cx=ndi.center_of_mass(b); print(f"{w} {im:10s} ({int(cy+y0):4d},{int(cx+x0):4d}) paint d={d:4.2f} mm | body area {A:5.2f} mm2 | mass {mass*px*px:8.1f} | logmass {lm*px*px:6.3f} | bg {bg:6.0f} top {top:6.0f}")
