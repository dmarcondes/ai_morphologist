"""Summary of the training frames: time of day, rendering of lwir, boxes by class and size. Writes writer/work/frames.csv"""
import numpy as np, json, os, csv
D='data'; rows=[]
for f in sorted(os.listdir(D)):
    m=json.load(open(f'{D}/{f}/frame.json')); t=np.load(f'{D}/{f}/frame_target.npz',allow_pickle=True)
    lw=np.load(f'{D}/{f}/lwir.npy').astype(float); rgb=np.load(f'{D}/{f}/rgb.npy')
    R,G,B=lw[...,0],lw[...,1],lw[...,2]; dRB=np.mean(np.abs(R-B)); dRG=np.mean(np.abs(R-G))
    b=t['boxes'].reshape(-1,4); c=t['classes']
    sz=np.sqrt(np.maximum((b[:,2]-b[:,0]+1)*(b[:,3]-b[:,1]+1),0)) if len(b) else np.array([])
    ap=np.array([s.startswith('ap') for s in c],bool) if len(c) else np.zeros(0,bool)
    rows.append(dict(frame=f,tod=m['time_of_day'],month=m['month'],dRB=round(dRB,2),dRG=round(dRG,2),grey=int(dRB<4 and dRG<4),
        n=len(b),n_ap=int(ap.sum()),n_at=int((~ap).sum()),
        at_med=round(float(np.median(sz[~ap])),1) if (~ap).any() else '',ap_med=round(float(np.median(sz[ap])),1) if ap.any() else '',
        rgb_mean=round(float(rgb.mean()),1),lw_mean=round(float(lw.mean()),1),lw_std=round(float(lw.mean(2).std()),1)))
w=csv.DictWriter(open('writer/work/frames.csv','w'),fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
import collections
print(collections.Counter((r['tod'],r['grey']) for r in rows))
print('boxes',sum(r['n'] for r in rows),'ap',sum(r['n_ap'] for r in rows),'at',sum(r['n_at'] for r in rows))
# runs of sessions
prev=None; start=None
for r in rows:
    key=(r['tod'],r['grey'])
    if key!=prev:
        if prev: print(start,'-',last,prev)
        start=r['frame']; prev=key
    last=r['frame']
print(start,'-',last,prev)
