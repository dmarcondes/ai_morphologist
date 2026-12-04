import sys, csv, numpy as np
sys.path.insert(0, ".")
from align_check import load
from multiprocessing import Pool
ROOT=sys.argv[1]; INV=sys.argv[2]
def ncc(x,y): x=x-x.mean(); y=y-y.mean(); return float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()+1e-9))
def best(A,B,R=8):
    # B (gt gray) vs A (dicom) ; returns (dy,dx) such that B[y,x] ~ A[y-dy, x-dx]
    h,w=A.shape; c={}
    for dy in range(-R,R+1):
        for dx in range(-R,R+1):
            a=A[R-dy:h-R-dy, R-dx:w-R-dx]; b=B[R:h-R, R:w-R]; c[(dy,dx)]=ncc(a,b)
    k=max(c,key=c.get); return k, c[k], c[(0,0)]
def job(row):
    grp,pid,view=row; a,G=load(grp,pid,view); g=G.mean(-1)
    over=(np.abs(G[...,0]-G[...,1])>30)|(np.abs(G[...,1]-G[...,2])>30)
    m=(a>np.percentile(a,60))&~over; ys,xs=np.nonzero(m)
    res=[]
    for q in (0.3,0.7):   # two independent crops along the breast
        cy=int(np.quantile(ys,q)); cx=int(np.median(xs[(ys>cy-50)&(ys<cy+50)])); h=200
        A=a[cy-h:cy+h,cx-h:cx+h]; B=g[cy-h:cy+h,cx-h:cx+h]
        # high-pass to emphasise structure
        from scipy import ndimage
        A=A-ndimage.uniform_filter(A,15); B=B-ndimage.uniform_filter(B,15)
        res.append(best(A,B))
    return dict(group=grp,patient=pid,view=view,s1=res[0][0],c1=round(res[0][1],3),c1_0=round(res[0][2],3),s2=res[1][0],c2=round(res[1][1],3),c2_0=round(res[1][2],3))
if __name__=="__main__":
    rows=[(r['group'],r['patient'],r['view']) for r in csv.DictReader(open(INV+"/inventory.csv"))]
    with Pool(6) as p: out=p.map(job,rows)
    with open(INV+"/alignment_ncc.csv","w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    import collections
    agree=[o for o in out if o['s1']==o['s2']]
    print("crops agree:",len(agree),"/",len(out))
    print("agreed shifts:",collections.Counter(o['s1'] for o in agree).most_common(10))
    print("disagree examples:",[(o['group'][:4],o['patient'],o['view'],o['s1'],o['c1'],o['s2'],o['c2']) for o in out if o['s1']!=o['s2']][:8])
    print("median NCC at best",np.median([o['c1'] for o in out]),"at zero",np.median([o['c1_0'] for o in out]))
