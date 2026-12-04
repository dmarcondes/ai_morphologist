"""Reviewer S, reply to the round-2 rebuttal: three checks.
1. Sites in view per registered frame at the LAB's definition (centre anywhere in the frame), ghosts removed.
2. Far tail of rho for the operator's own anchors (objects with sensor log-odds >= 0; lab's full.pkl): for anchors
   that are in a box, distance to the nearest other anchor in units of the frame's d0.
3. P(box | real AP site in view) by session and size, split by thermal contrast and by visible contrast."""
import pickle, numpy as np, sys, csv, collections
D='/lab'
sys.path.insert(0,D+'/work/r2/layout'); import layout_tools as lt
GHOST={'morning:13','morning:14','morning:15','morning:17','morning:19','morning:20','morning:23','noon:19'}
def sess(f): i=int(f[1:]); return 'morning' if i<=75 else ('noon' if i<=158 else 'afternoon')
# 1
n_all=collections.defaultdict(list); n_real=collections.defaultdict(list)
for i in range(1,218):
    f=f'f{i:04d}'
    if not lt.registered(f): continue
    S=lt.sites_in_view(f,0)
    n_all[sess(f)].append(len(S)); n_real[sess(f)].append(sum(s['label'] not in GHOST for s in S))
print('1. sites in view, centre anywhere in the frame (registered frames)')
for s in ('morning','noon','afternoon'):
    print('  ',s,'n',len(n_all[s]),'all sites mean %.1f sd %.1f | ghosts removed mean %.1f sd %.1f'%(np.mean(n_all[s]),np.std(n_all[s]),np.mean(n_real[s]),np.std(n_real[s])))
a=np.concatenate(list(n_all.values())); r=np.concatenate(list(n_real.values()))
print('   all: all sites mean %.2f sd %.2f | ghosts removed mean %.2f sd %.2f'%(a.mean(),a.std(),r.mean(),r.std()))
# 2
full=pickle.load(open(D+'/work/r2/runs/final_r2/full.pkl','rb'))
def bdist(pts,boxes):
    y=pts[:,0:1]; x=pts[:,1:2]
    dy=np.maximum(np.maximum(boxes[None,:,0]-y,y-boxes[None,:,2]),0); dx=np.maximum(np.maximum(boxes[None,:,1]-x,x-boxes[None,:,3]),0)
    return np.hypot(dy,dx)
rho_in=[]; rho_out=[]; frames=0
for fid,v in full.items():
    a=v['L_sensor']>=0
    if a.sum()<4: continue
    pts=np.c_[v['y'][a],v['x'][a]]; d=np.hypot(*(pts[:,None]-pts[None]).transpose(2,0,1)); np.fill_diagonal(d,1e9); nn=d.min(1); d0=np.median(nn)
    if np.std(nn)/np.mean(nn)>=0.5: continue
    frames+=1
    boxes=np.load(f'{D}/data/{fid}/frame_target.npz',allow_pickle=True)['boxes'].astype(float)
    inb=(bdist(pts,boxes)<=2).any(1) if len(boxes) else np.zeros(len(pts),bool)
    rho_in+=list(nn[inb]/d0); rho_out+=list(nn[~inb]/d0)
ri=np.array(rho_in); ro=np.array(rho_out)
print('2. frames where a spacing law would apply (>=4 anchors, cv<0.5):',frames)
print('   anchors in a box: n %d, rho percentiles 50/95/99/99.9/max: %s ; share >2: %.4f (%d), >2.5: %.4f (%d), >3: %.4f (%d), >4: %.4f (%d)'%(len(ri),np.round(np.percentile(ri,[50,95,99,99.9,100]),2),(ri>2).mean(),(ri>2).sum(),(ri>2.5).mean(),(ri>2.5).sum(),(ri>3).mean(),(ri>3).sum(),(ri>4).mean(),(ri>4).sum()))
print('   anchors on no box: n %d, share >2: %.3f (%d), >3: %.3f (%d), >4: %.3f (%d)'%(len(ro),(ro>2).mean(),(ro>2).sum(),(ro>3).mean(),(ro>3).sum(),(ro>4).mean(),(ro>4).sum()))
# 3
R=[r for r in csv.DictReader(open(D+'/reviews/S2_A_cases.tsv'),delimiter='\t') if r['site'] not in GHOST and r['cls'].startswith('ap')]
print('3. P(box | real AP site in view): boxed/n; thermal quiet (|zth|<2) | thermal loud (|zth|>=2)   [zth unshifted, at the predicted centre]')
for s in ('morning','noon','afternoon'):
    for lo,hi in ((0,9),(9,99)):
        S=[r for r in R if r['session']==s and lo<=float(r['exp_size'])<hi]
        q=[r for r in S if abs(float(r['zth']))<2]; l=[r for r in S if abs(float(r['zth']))>=2]
        f=lambda T:'%d/%d'%(sum(int(r['boxed']) for r in T),len(T))
        med=np.median([float(r['dE_sd']) for r in S]) if S else 0
        vq=[r for r in S if float(r['dE_sd'])<med]; vl=[r for r in S if float(r['dE_sd'])>=med]
        print('  ',s,'size %d-%d px:'%(lo,hi),'thermal quiet',f(q),'| loud',f(l),'|| visible contrast below the cell median',f(vq),'| above',f(vl))

# 4. The plot as one connected component of the anchors (single linkage at t*d0): anchors outside the largest component
from scipy.sparse.csgraph import connected_components
print('4. anchors outside the largest single-linkage component of the frame (frames where the law applies)')
for t in (2.0,2.5,3.0):
    out_in=0; out_no=0; tot_in=0; tot_no=0; rows=[]; ties=0
    for fid,v in full.items():
        a=v['L_sensor']>=0
        if a.sum()<4: continue
        pts=np.c_[v['y'][a],v['x'][a]]; d=np.hypot(*(pts[:,None]-pts[None]).transpose(2,0,1)); dd=d.copy(); np.fill_diagonal(dd,1e9); nn=dd.min(1); d0=np.median(nn)
        if np.std(nn)/np.mean(nn)>=0.5: continue
        n,lab=connected_components(d<=t*d0)
        cnt=np.bincount(lab); big=np.argmax(cnt); ties+=int((cnt==cnt.max()).sum()>1)
        boxes=np.load(f'{D}/data/{fid}/frame_target.npz',allow_pickle=True)['boxes'].astype(float)
        inb=(bdist(pts,boxes)<=2).any(1) if len(boxes) else np.zeros(len(pts),bool)
        o=lab!=big; out_in+=int((o&inb).sum()); out_no+=int((o&~inb).sum()); tot_in+=int(inb.sum()); tot_no+=int((~inb).sum())
        for p,ls,ib in zip(pts[o],v['L_sensor'][a][o],inb[o]): rows.append((fid,int(p[0]),int(p[1]),round(float(ls),1),int(ib),int(cnt[big]),int(a.sum())))
    print('   linkage %.1f d0: in a box: %d of %d outside | on no box: %d of %d outside | frames with tied largest components: %d'%(t,out_in,tot_in,out_no,tot_no,ties))
    if t==2.5:
        for r in rows: print('      ',r)
# near side
print('5. near side: anchors in a box with rho < 0.5: %d of %d; < 0.6: %d; anchors on no box with rho < 0.5: %d of %d'%((ri<0.5).sum(),len(ri),(ri<0.6).sum(),(ro<0.5).sum(),len(ro)))
