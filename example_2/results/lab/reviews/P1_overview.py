import numpy as np, json, os, sys, collections
D='/lab/data'
ids=sorted(os.listdir(D))
rows=[]
for i in ids:
    m=json.load(open(f'{D}/{i}/frame.json'))
    t=np.load(f'{D}/{i}/frame_target.npz',allow_pickle=True)
    b=t['boxes']; c=t['classes']
    l=np.load(f'{D}/{i}/lwir.npy')
    grey = np.abs(l[...,0].astype(int)-l[...,2].astype(int)).mean()<3
    h=(b[:,2]-b[:,0]+1) if len(b) else np.array([]); w=(b[:,3]-b[:,1]+1) if len(b) else np.array([])
    at=np.array([x.startswith('at') for x in c]) if len(c) else np.array([],bool)
    sz=np.sqrt(h*w) if len(b) else np.array([])
    rows.append((i,m['time_of_day'],m['month'],'G' if grey else 'C',len(b),int(at.sum()),int((~at).sum()),
                 np.median(sz[at]) if at.any() else np.nan, np.median(sz[~at]) if (~at).any() else np.nan))
for r in rows: print('%s %-9s %s %s n=%2d at=%2d ap=%2d atsz=%5.1f apsz=%5.1f'%r)
