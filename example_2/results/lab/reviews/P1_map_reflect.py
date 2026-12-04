"""Do the session maps (from /tmp/revP/map/sites.csv, sites seen in >=3 frames) match each other under a similarity WITH or WITHOUT
reflection? Exhaustive over ordered pairs of correspondences; inliers within tol (AT units). Null: same test after replacing map B by
a random point set with the same hard-core spacing and extent."""
import csv, numpy as np, itertools
S={}
for r in csv.DictReader(open('/tmp/revP/map/sites.csv')):
    if int(r['n_frames'])>=3: S.setdefault(r['sess'],[]).append((float(r['x']),float(r['y'])))
S={k:np.array(v) for k,v in S.items()}
def best(A,B,refl,tol=0.35,smin=0.67,smax=1.5):
    a=A[:,0]+1j*A[:,1]; b=B[:,0]+1j*B[:,1]
    if refl: a=np.conj(a)
    bestn=0
    for i,j in itertools.permutations(range(len(a)),2):
        da=a[j]-a[i]
        for k,l in itertools.permutations(range(len(b)),2):
            m=(b[l]-b[k])/da
            if not (smin<=abs(m)<=smax): continue
            t=a*m+(b[k]-a[i]*m)
            d=np.abs(t[:,None]-b[None,:])
            # one-to-one greedy count
            n=int((d.min(1)<tol*1.0).sum()); n=min(n,int((d.min(0)<tol).sum()))
            bestn=max(bestn,n)
    return bestn
rng=np.random.default_rng(0)
def rand_like(B):
    lo=B.min(0); hi=B.max(0); P=[]
    while len(P)<len(B):
        p=rng.uniform(lo,hi)
        if all(np.hypot(*(p-q))>1.4 for q in P): P.append(p)
    return np.array(P)
for x,y in [('morning','noon'),('morning','afternoon'),('noon','afternoon')]:
    A,B=S[x],S[y]
    n0=best(A,B,False); n1=best(A,B,True)
    null=[best(A,rand_like(B),False) for _ in range(6)]
    print(f'{x}->{y}: sites {len(A)},{len(B)}  inliers similarity {n0}, with reflection {n1}; null (random B) {sorted(null)}')
