import numpy as np, os, json
from scipy import ndimage as ndi
IM=['CC_recent','MLO_recent','CC_prior','MLO_prior']
tot={}
print('per-woman: candidates with u>=5 / 6 / 8 (CC_recent,MLO_recent,CC_prior,MLO_prior); paint strokes (area>=10) hit by cand u>=5 / total')
allp=[]; 
for w in sorted(os.listdir('data')):
    s=[]
    for im in IM:
        c=np.load(f'work/cand/{w}_{im}.npz')['c']; tg=np.load(f'data/{w}/{im}_target.npz')
        lab,n=ndi.label(ndi.binary_dilation(tg['mc_mask'],iterations=3))
        hit=np.zeros(n+1); 
        li=lab[c[:,0].astype(int),c[:,1].astype(int)]
        for l,u in zip(li,c[:,3]):
            if l>0: hit[l]=max(hit[l],u)
        areas=ndi.sum(tg['mc_mask'],lab,range(1,n+1)) if n else []
        big=[k for k in range(1,n+1) if areas[k-1]>=10]
        allp+= [(w,im,hit[k],areas[k-1]) for k in big]
        s.append(f"{(c[:,3]>=5).sum():4d}/{(c[:,3]>=6).sum():3d}/{(c[:,3]>=8).sum():3d} p{sum(hit[k]>=5 for k in big)}/{len(big)}")
    print(w,' | '.join(s))
h=np.array([p[2] for p in allp])
print('paint strokes (area>=10):',len(h),'max-u quantiles 5,10,25,50:',np.quantile(h,[.05,.1,.25,.5]).round(1),' frac hit u>=4,5,6,8:',[(h>=q).mean().round(3) for q in (4,5,6,8)])
print('missed (u<5):'); 
for p in allp:
    if p[2]<5: print('  ',p[0],p[1],round(float(p[2]),1),int(p[3]))
