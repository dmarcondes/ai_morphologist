"""Reviewer S round 2: the operator's answers by the radius of the answered object (the lab's own run file
work/r2/runs/final_r2/full.pkl): on a box / on an unboxed real site / on a ghost site / elsewhere.
Also sensors-only evidence pattern (U = visible, thermal evidences) of the answers."""
import pickle, numpy as np, sys, csv
D='/lab'
sys.path.insert(0,D+'/work/r2/layout'); import layout_tools as lt
GHOST={'morning:13','morning:14','morning:15','morning:17','morning:19','morning:20','morning:23','noon:19'}
full=pickle.load(open(D+'/work/r2/runs/final_r2/full.pkl','rb'))
def match(pts,sc,boxes):
    n=len(pts); m=len(boxes); tp=-np.ones(n,int); pt=-np.ones(m,int)
    if m==0: return tp,pt
    y=pts[:,0:1]; x=pts[:,1:2]
    dy=np.maximum(np.maximum(boxes[None,:,0]-y,y-boxes[None,:,2]),0); dx=np.maximum(np.maximum(boxes[None,:,1]-x,x-boxes[None,:,3]),0)
    Dm=np.hypot(dy,dx)
    for i in np.argsort(-sc,kind='stable'):
        c=np.where((Dm[i]<=2)&(pt<0))[0]
        if len(c): j=c[np.argmin(Dm[i,c])]; tp[i]=j; pt[j]=i
    return tp,pt
rows=[]; tot=[0,0,0]
for fid,v in full.items():
    t=np.load(f'{D}/data/{fid}/frame_target.npz',allow_pickle=True); boxes=t['boxes'].astype(float); cls=[str(c) for c in t['classes']]
    a=v['L']>=0; pts=np.c_[v['y'][a],v['x'][a]]; sc=v['L'][a]; r=v['r'][a]; U=v['U'][a]; Ls=v['L_sensor'][a]
    tp,pt=match(pts,sc,boxes)
    tot[0]+=sum(1 for j,c in enumerate(cls) if pt[j]<0 and c.startswith('ap')); tot[1]+=sum(1 for j,c in enumerate(cls) if pt[j]<0 and c.startswith('at')); tot[2]+=int((tp<0).sum())
    reg=lt.registered(fid)
    if reg and len(pts): c=lt.classify_points(fid,pts)
    for i in range(len(pts)):
        if tp[i]>=0: cat='box'
        elif not reg: cat='unreg'
        elif c['site'][i]>=0 and not c['boxed'][i]: cat='ghost' if lt.site_label(int(c['site'][i])) in GHOST else 'unboxed_mine'
        elif c['site'][i]>=0: cat='dup'
        else: cat='none'
        rows.append((fid,pts[i,0],pts[i,1],sc[i],r[i],cat,U[i,0],U[i,1],Ls[i]))
    # missed boxes radii
print('re-count from full.pkl (AP missed, AT missed, no box):',tot)
R=np.array([(x[4],x[3],x[6],x[7],x[8]) for x in rows]); C=np.array([x[5] for x in rows])
print('\nanswers by radius of the answered object: on box | on unboxed real mine | elsewhere(none+ghost+dup) | unregistered | share on box')
for lo,hi in ((0,2.6),(2.6,3.2),(3.2,4.5),(4.5,6.5),(6.5,10),(10,16),(16,40)):
    m=(R[:,0]>=lo)&(R[:,0]<hi); b=(C[m]=='box').sum(); u=(C[m]=='unboxed_mine').sum(); n=((C[m]=='none')|(C[m]=='ghost')|(C[m]=='dup')).sum(); un=(C[m]=='unreg').sum()
    print(f'  r {lo:4.1f}-{hi:4.1f} px: {b:4d} | {u:3d} | {n:3d} | {un:2d} | {b/max(m.sum(),1):.2f}')
print('ghost-site answers:',(C=='ghost').sum())
with open('/tmp/S2/H/answers_by_radius.tsv','w') as f:
    f.write('frame\ty\tx\tscore\tr\tcat\tuV\tuTh\tLsensor\n')
    for x in rows: f.write('\t'.join(str(round(z,3)) if not isinstance(z,str) else z for z in x)+'\n')
# missed boxes: box half-size
