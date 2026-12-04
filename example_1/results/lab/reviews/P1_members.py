"""For each ROI (39 targets, 15 false answers) of the recent images: the lab's single-view groups whose centre lies
within 8 mm of the ROI centre (from /tmp/rp/dump), and the raw evidence S of their members: how many members are
calcifications on their own (S >= ln 12), the largest and median S, octaves, and how many alive particles with
S >= ln 12 lie within 6 mm of the ROI centre.  -> /tmp/rp/members.txt"""
import pickle, csv, os, math, numpy as np
T=math.log(12); out=[]
for r in csv.DictReader(open('/tmp/rp/rois.csv')):
    f=f"/tmp/rp/dump/{r['woman']}_{r['view']}_recent.pkl"
    if not os.path.exists(f): out.append(f"{r['id']:12s} dump missing"); continue
    d=pickle.load(open(f,'rb')); o=np.asarray(d['o']); S=np.asarray(d['S']); al=np.asarray(d['alive']); px=d['px']
    cy,cx=float(r['cy']),float(r['cx'])
    dist=np.hypot(o[:,0]-cy,o[:,1]-cx)*px
    near=al&(dist<=6)
    line=f"{r['id']:12s} {r['kind']:6s} final={r['score'] or '-':>5s} | alive<=6mm: n={int(near.sum()):3d} S>=ln12: {int((near&(S>=T)).sum()):2d} S>=5: {int((near&(S>=5)).sum()):2d} maxS={S[near].max() if near.any() else float('nan'):6.2f}"
    gs=[g for g in d['regions'] if math.hypot(g['cy']-cy,g['cx']-cx)*px<=8]
    for g in sorted(gs,key=lambda g:-g['score'])[:2]:
        m=np.asarray(g['mem'],int); Sm=np.sort(S[m])[::-1]; oc=np.bincount(o[m,2].astype(int),minlength=4)
        line+=f"\n      group score={g['score']:6.2f} k={g['k']:2d} r={g['r']:.1f} s={g['s']:+.1f} | members S>=ln12: {int((Sm>=T).sum()):2d} S>=5: {int((Sm>=5).sum()):2d} | S sorted: "+' '.join(f'{v:.1f}' for v in Sm[:12])+f" | octaves {oc.tolist()}"
    out.append(line)
open('/tmp/rp/members.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
