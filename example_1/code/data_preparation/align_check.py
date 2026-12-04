import sys, os, csv, struct, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from multiprocessing import Pool
ROOT=sys.argv[1]; INV=sys.argv[2]
def load(grp,pid,view):
    files={x.lower():x for x in os.listdir(f"{ROOT}/{grp}/{pid}")}
    d=open(f"{ROOT}/{grp}/{pid}/"+files[f"{view}.dcm".lower()],"rb").read()
    i=d.find(b'\xe0\x7f\x10\x00OW'); n=struct.unpack("<I",d[i+8:i+12])[0]
    G=np.array(Image.open(f"{ROOT}/{grp}/{pid}/"+files[f"{view}_gt.jpg".lower()]).convert("RGB")).astype(np.float32)
    a=np.frombuffer(d[i+12:i+12+n],dtype="<u2")[:G.shape[0]*G.shape[1]].reshape(G.shape[:2]).astype(np.float32)
    return a,G
def phase_shift(x,y):
    X=np.fft.fft2(x-x.mean()); Y=np.fft.fft2(y-y.mean()); R=X*np.conj(Y); R/=np.abs(R)+1e-9
    r=np.fft.ifft2(R).real; k=np.unravel_index(np.argmax(r),r.shape)
    s=[(k[j] if k[j]<r.shape[j]//2 else k[j]-r.shape[j]) for j in (0,1)]; return s, float(r.max())
def job(row):
    grp,pid,view=row
    a,G=load(grp,pid,view); g=G.mean(-1)
    over=(np.abs(G[...,0]-G[...,1])>30)|(np.abs(G[...,1]-G[...,2])>30)   # coloured marks/text
    m=(a>np.percentile(a,60))&~over
    ys,xs=np.nonzero(m); cy,cx=int(np.median(ys)),int(np.median(xs)); h=512
    y0,x0=max(cy-h,0),max(cx-h,0); A=a[y0:y0+2*h,x0:x0+2*h]; B=g[y0:y0+2*h,x0:x0+2*h]
    s,pk=phase_shift(B,A)
    mm=m[y0:y0+2*h,x0:x0+2*h]
    c0=np.corrcoef(A[mm],B[mm])[0,1]
    # is the display mapping monotone? rank correlation proxy
    from scipy.stats import spearmanr
    rho=spearmanr(A[mm][::50],B[mm][::50]).correlation
    return dict(group=grp,patient=pid,view=view,shift_dy=s[0],shift_dx=s[1],phase_peak=round(pk,3),pearson=round(float(c0),3),spearman=round(float(rho),3))
if __name__=="__main__":
    rows=[(r['group'],r['patient'],r['view']) for r in csv.DictReader(open(INV+"/inventory.csv"))]
    with Pool(6) as p: out=p.map(job,rows)
    with open(INV+"/alignment.csv","w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    import collections
    print(collections.Counter((o['shift_dy'],o['shift_dx']) for o in out).most_common(10))
    print("pearson median",np.median([o['pearson'] for o in out]),"spearman median",np.median([o['spearman'] for o in out]),"min spearman",min(o['spearman'] for o in out))
    print("peak median",np.median([o['phase_peak'] for o in out]),"min",min(o['phase_peak'] for o in out))
