"""Contact sheet of the members of lab groups: one row per ROI, one tile per member (strongest S first),
each tile 41x41 px of the raw image, grey window = 0.5th percentile to maximum of the tile,
magnified 4x. Under each tile: S.  Usage: python reviews/P1_membersheet.py out.png id1 id2 ..."""
import sys, pickle, csv, math, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out=sys.argv[1]; ids=sys.argv[2:]; R={r['id']:r for r in csv.DictReader(open('/tmp/rp/rois.csv'))}
NC=10; H=20
fig,ax=plt.subplots(len(ids),NC,figsize=(NC*1.6,len(ids)*1.8),squeeze=False)
for i,id_ in enumerate(ids):
    r=R[id_]; w,v=r['woman'],r['view']; d=pickle.load(open(f'/tmp/rp/dump/{w}_{v}_recent.pkl','rb'))
    a=np.load(f'data/{w}/{v}_recent.npy',mmap_mode='r'); o=np.asarray(d['o']); S=np.asarray(d['S']); px=d['px']
    cy,cx=float(r['cy']),float(r['cx'])
    gs=sorted([g for g in d['regions'] if math.hypot(g['cy']-cy,g['cx']-cx)*px<=8],key=lambda g:-g['score'])
    if gs: m=np.asarray(gs[0]['mem'],int)
    else:
        al=np.asarray(d['alive']); m=np.nonzero(al&(np.hypot(o[:,0]-cy,o[:,1]-cx)*px<=6))[0]
    m=m[np.argsort(-S[m])][:NC]
    for j in range(NC):
        A=ax[i,j]; A.set_xticks([]); A.set_yticks([])
        if j>=len(m): A.axis('off'); continue
        y,x=int(o[m[j],0]),int(o[m[j],1]); t=np.asarray(a[max(y-H,0):y+H+1,max(x-H,0):x+H+1],float); med=np.median(t)
        A.imshow(t,cmap="gray",vmin=np.percentile(t,0.5),vmax=t.max(),interpolation="nearest")
        A.set_xlabel(f'S={S[m[j]]:.1f} o{int(o[m[j],2])}',fontsize=7)
        if j==0: A.set_ylabel(f"{id_}\n{r['kind']}",fontsize=7)
plt.tight_layout(); plt.savefig(out,dpi=110)
