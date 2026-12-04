import sys; sys.path.insert(0,'/lab/reviews')
from S1_C_common import *
from scipy.spatial import cKDTree, ConvexHull
from scipy.spatial.distance import pdist
rng=np.random.default_rng(0)
Sd={r['frame']:float(r['s']) for r in csv.DictReader(open('/tmp/S1/C_scale.tsv'),delimiter='\t')}
def grp(s): return 's<14' if s<14 else ('14-20' if s<20 else ('20-32' if s<=32 else '>32'))
P=[1,5,25,50,75,95,99]
nn={}; bins=np.arange(0,10.01,0.5); Hobs=np.zeros(len(bins)-1); Hrnd=np.zeros(len(bins)-1)
R4rank=[];R4=[];R4r=[];CV=[];CVr=[];hull={}; apat=[]; same=[]; samechance=[]
def nn2stats(p):
    t=cKDTree(p); d,i=t.query(p,3)
    v=p[i[:,1:]]-p[:,None,:]; th=np.arctan2(v[...,0],v[...,1]).ravel()
    return abs(np.mean(np.exp(4j*th))), d[:,1].std()/d[:,1].mean()
out=open('/tmp/S1/C_layout_frames.tsv','w'); out.write('frame\tsession\ts\tn\tR4\tR4_rand_med\tcv_nn\tcv_nn_rand_med\thull_frac\n')
for fid in IDS:
    b,c,m,th=load(fid); s=Sd[fid]; n=len(b)
    if n<2: continue
    p=np.c_[(b[:,0]+b[:,2])/2,(b[:,1]+b[:,3])/2]
    t=cKDTree(p); d,_=t.query(p,2); dn=d[:,1]/s
    for key in ['all',session(fid),grp(s)]: nn.setdefault(key,[]).extend(dn)
    Hobs+=np.histogram(pdist(p)/s,bins)[0]
    rr4=[];rcv=[]
    for k in range(200):
        q=rng.uniform([0,0],[H,W],(n,2)); Hrnd+=np.histogram(pdist(q)/s,bins)[0]/200
        if n>=8 and k<200:
            a,cv=nn2stats(q); rr4.append(a); rcv.append(cv)
    r4=cv=np.nan
    if n>=8:
        r4,cv=nn2stats(p); R4.append(r4);CV.append(cv);R4r.append(np.median(rr4));R4rank.append(np.mean(np.array(rr4)<r4));CVr.append(np.median(rcv))
    hf=np.nan
    if n>=3:
        corners=np.r_[b[:,[0,1]],b[:,[0,3]],b[:,[2,1]],b[:,[2,3]]]
        try: hf=ConvexHull(corners).volume/(H*W)
        except Exception: hf=np.nan
        hull.setdefault(grp(s),[]).append(hf)
    out.write(f'{fid}\t{session(fid)}\t{s:.2f}\t{n}\t{r4:.3f}\t{np.median(rr4) if rr4 else np.nan:.3f}\t{cv:.3f}\t{np.median(rcv) if rcv else np.nan:.3f}\t{hf:.3f}\n')
    # (e)
    at=np.array([x.startswith('at') for x in c]); 
    if at.any() and (~at).any():
        apat.extend(cKDTree(p[at]).query(p[~at])[0]/s)
    _,j=t.query(p,2); j=j[:,1]
    same.extend((c==c[j]).tolist())
    # chance: prob that a random other target in frame has same class
    for i in range(n): samechance.append(np.mean(np.delete(c,i)==c[i]))
    # also AP/AT level
    if 'sameAT' not in globals(): sameAT=[];sameATch=[]
    sameAT.extend((at==at[j]).tolist())
    for i in range(n): sameATch.append(np.mean(np.delete(at,i)==at[i]))
out.close()
print('(a) NN/s percentiles',P)
for k in ['all','morning','noon','afternoon','s<14','14-20','20-32','>32']:
    print(f'{k}\t{len(nn[k])}\t'+'\t'.join(f'{v:.2f}' for v in np.percentile(nn[k],P)))
print('(b) g(d/s)')
with open('/tmp/S1/C_pair_corr.tsv','w') as f:
    f.write('d_lo\td_hi\tobs\trand\tg\n')
    for a,o,r in zip(bins[:-1],Hobs,Hrnd):
        f.write(f'{a}\t{a+.5}\t{o:.0f}\t{r:.1f}\t{o/r:.3f}\n'); print(f'{a:.1f}\t{o:.0f}\t{r:.1f}\t{o/r:.2f}')
print('(c) frames>=8:',len(R4),'R4 med obs/rand',np.median(R4),np.median(R4r),'pct obs 25/75',np.percentile(R4,[25,75]),
 'frac frames R4 above own-random 95th pct',np.mean(np.array(R4rank)>=0.95)); print(' CV nn med obs/rand',np.median(CV),np.median(CVr),np.percentile(CV,[10,25,75,90]))
print('(d) hull frac by group')
for k in ['s<14','14-20','20-32','>32']: v=hull.get(k,[]); print(k,len(v),np.percentile(v,[5,25,50,75,95]).round(2))
print('(e) AP->nearest AT /s',len(apat),np.percentile(apat,P).round(2))
h=np.histogram(apat,np.arange(0,8.01,0.5))[0]; print(' hist0.5',h)
print(' same exact class NN',np.mean(same),'chance',np.mean(samechance),'n',len(same))
print(' same AP/AT NN',np.mean(sameAT),'chance',np.mean(sameATch))
