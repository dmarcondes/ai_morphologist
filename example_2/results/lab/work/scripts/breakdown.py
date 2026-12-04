import sys, numpy as np, glob, os, json
sys.path.insert(0,'work/lib'); import evalmines
run=sys.argv[1]; thr=float(sys.argv[2]) if len(sys.argv)>2 else None
P=np.load('work/runs/%s/pred.npz'%run)
fids=sorted(os.path.basename(p) for p in glob.glob('data/f*')); rows=[]; fa=[]
for f in fids:
    t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); B=t['boxes']; C=[str(c) for c in t['classes']]
    th=float(P[f+'_thr']) if thr is None else thr
    r=evalmines.count(P[f],th,B,C); fa.append(r['fa'])
    rb=np.sqrt((B[:,2]-B[:,0]+1)*(B[:,3]-B[:,1]+1))/2 if len(B) else np.zeros(0)
    for i in range(len(B)): rows.append((int(f[1:]),C[i],rb[i],r['taken'][i]))
fi=np.array([r[0] for r in rows]); cl=np.array([r[1] for r in rows]); rb=np.array([r[2] for r in rows]); tk=np.array([r[3] for r in rows]); fa=np.array(fa)
print('recall by half-size: '+' '.join('%d-%d:%.2f(n%d)'%(lo,hi,tk[(rb>=lo)&(rb<hi)].mean(),((rb>=lo)&(rb<hi)).sum()) for lo,hi in [(0,4),(4,6),(6,8),(8,11),(11,14),(14,18),(18,24),(24,40)]))
print('recall by class: '+' '.join('%s:%.2f'%(c,tk[cl==c].mean()) for c in sorted(set(cl))))
print('by 20-frame block  recall | FA: '+' '.join('%d:%.2f|%d'%(a,tk[(fi>=a)&(fi<a+20)].mean(),fa[a-1:a+19].sum()) for a in range(1,218,20)))
worst=np.argsort(-(fa+np.array([ (~tk[fi==i+1]).sum() for i in range(217)])))[:12]
print('worst frames (miss,fa): '+' '.join('f%04d(%d,%d)'%(i+1,(~tk[fi==i+1]).sum(),fa[i]) for i in worst))
