"""Checks for the reply to the rebuttal (Reviewer P, round 1).
(1) Spacing law per session, boxes only (rho = NN distance / frame median NN distance).
(2) C5 as written takes, for a not-yet-found mine, the NN law among the frame's anchors. Is the distance from a MISSED target to the nearest
    answer distributed like the NN distance among the answers of the same frame? Share of missed targets nearer than the frame's smallest
    answer-to-answer NN distance (the in-frame 'hard core'), and nearer than its 2nd smallest; same for a target-free emulation: delete one
    answer at random and measure its distance to the nearest remaining answer in units of the remaining answers' d0.
(3) The 22 false answers on a physical mine without a box: in how many frames is that site boxed?
(4) The 'hole' of f0160-f0163: is it one ground point of the afternoon layout, how far from the nearest site, in how many frames in view?"""
import numpy as np, os, sys, json, csv, pickle, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L
ids=sorted(os.listdir(f'{L}/data')); rng=np.random.default_rng(0)
def nnd(P):
    D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1)); np.fill_diagonal(D,np.inf); return D.min(1)
# (1)
R=collections.defaultdict(list)
for i in ids:
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); b=t['boxes']; tod=json.load(open(f'{L}/data/{i}/frame.json'))['time_of_day']
    if len(b)<4: continue
    nn=nnd(np.c_[(b[:,0]+b[:,2])/2,(b[:,1]+b[:,3])/2]); R[tod]+=list(nn/np.median(nn))
print('(1) rho of boxes, quantiles 5/25/50/75/95, by session')
for s in ['morning','noon','afternoon']: print('    %-9s n=%4d %s'%(s,len(R[s]),np.round(np.percentile(R[s],[5,25,50,75,95]),2)))
# (2)
below1=below2=n=0; q_miss=[]; q_del=[]; below1d=nd=0
for i in ids:
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); b=t['boxes']
    o=np.load(f'{L}/organiser_runs/round_1/outputs/{i}.npz'); pts,found,used=match(b,o['mines'],float(o['threshold']))
    if len(pts)<5: continue
    P=pts[:,:2]; nn=np.sort(nnd(P)); d0=np.median(nn)
    for k in np.where(found<0)[0]:
        c=np.array([(b[k,0]+b[k,2])/2,(b[k,1]+b[k,3])/2]); d=np.hypot(*(P-c).T).min()
        n+=1; below1+=d<nn[0]; below2+=d<nn[1]; q_miss.append(d/d0)
    for j in range(len(P)):          # delete-one emulation, no target used
        Q=np.delete(P,j,0); nq=np.sort(nnd(Q)); d=np.hypot(*(Q-P[j]).T).min(); q_del.append(d/np.median(nq)); nd+=1; below1d+=d<nq[0]
print('(2) frames with >=5 answers: missed targets %d; nearer to an answer than the smallest NN distance among the answers: %d (%.2f); than the 2nd smallest: %d (%.2f)'%(n,below1,below1/n,below2,below2/n))
print('    rho quantiles 5/25/50/75/95: missed targets %s ; delete-one answers %s (below in-frame minimum: %.2f)'%(np.round(np.percentile(q_miss,[5,25,50,75,95]),2),np.round(np.percentile(q_del,[5,25,50,75,95]),2),below1d/nd))
# (3)
M=pickle.load(open('/tmp/revP/map/maps.pkl','rb'))
nfr={s:np.bincount(np.concatenate([v[v>=0] for v in M[s]['assign'].values()]),minlength=len(M[s]['sites'])) for s in M}
c=collections.Counter(); lst=collections.defaultdict(int)
for r in csv.DictReader(open('/tmp/revP/map/false_answers_vs_map.csv')):
    if r['within_0p5AT']=='1' and r['site_boxed_in_frame']=='0':
        k=nfr[r['sess']][int(r['nearest_site'])]; lst[(r['sess'],int(r['nearest_site']),int(k))]+=1
print('(3) false answers on an unboxed mine site: (session, site, frames in which the site is boxed) -> answers')
for k,v in sorted(lst.items(),key=lambda kv:-kv[1]): print('    ',k,v)
print('    on sites boxed in >=7 frames: %d ; in 2-4 frames: %d ; once: %d'%(sum(v for k,v in lst.items() if k[2]>=7),sum(v for k,v in lst.items() if 2<=k[2]<=4),sum(v for k,v in lst.items() if k[2]<=1)))
# (4)
A=M['afternoon']; pos=[]
for r in csv.DictReader(open('/tmp/revP/map/false_answers_vs_map.csv')):
    if r['frame'] in ('f0160','f0161','f0162','f0163'):
        a,bb=A['G'][r['frame']]; z=a*(float(r['x'])+1j*float(r['y']))+bb; pos.append(z)
        print('(4) %s answer -> map point (%.2f, %.2f) AT units; nearest site %s at %.2f AT'%(r['frame'],z.real,z.imag,r['nearest_site'],float(r['dist_AT'])))
pos=np.array(pos); zc=pos.mean(); print('    spread of the four map points around their mean: max %.2f AT'%np.abs(pos-zc).max())
print('    distance from that point to every afternoon site, sorted (AT):',np.round(np.sort(np.abs(A['sites']-zc))[:4],2))
inview=0; frames=[]
for f,(a,bb) in A['G'].items():
    zf=(zc-bb)/a; m=0.5/abs(a)
    if m<=zf.real<=639-m and m<=zf.imag<=511-m: inview+=1; frames.append(f)
print('    registered afternoon frames in which that point is in view: %d of %d : %s'%(inview,len(A['G']),' '.join(sorted(frames))))
# (2b) the same by class of the missed target, and with the in-frame 'hard core' taken as the answers' minimum NN distance
res=collections.defaultdict(lambda:[0,0,[]])
for i in ids:
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); b=t['boxes']
    o=np.load(f'{L}/organiser_runs/round_1/outputs/{i}.npz'); pts,found,used=match(b,o['mines'],float(o['threshold']))
    if len(pts)<5: continue
    P=pts[:,:2]; nn=np.sort(nnd(P)); d0=np.median(nn)
    for k in np.where(found<0)[0]:
        c=np.array([(b[k,0]+b[k,2])/2,(b[k,1]+b[k,3])/2]); d=np.hypot(*(P-c).T).min(); key=str(t['classes'][k])[:2]
        res[key][0]+=1; res[key][1]+=d<nn[0]; res[key][2].append(d/d0)
for k,(n_,bl,q) in res.items(): print('(2b) missed %s: n=%d, inside the answers\' own minimum spacing: %d (%.2f); rho quantiles 5/25/50/75/95 %s'%(k,n_,bl,bl/n_,np.round(np.percentile(q,[5,25,50,75,95]),2)))
# (5) thermal-made false answers (lab table errors_final3.tsv: u_V<4, u_Th>=6) by session and by 'on a physical mine without a box'
on={}
for r in csv.DictReader(open('/tmp/revP/map/false_answers_vs_map.csv')): on[(r['frame'],int(float(r['y'])),int(float(r['x'])))]=(r['within_0p5AT']=='1' and r['site_boxed_in_frame']=='0')
cnt=collections.Counter()
for x in csv.DictReader(open(f'{L}/work/tables/errors_final3.tsv'),delimiter='\t'):
    if x['kind']=='fa' and float(x['u_V'])<4 and float(x['u_Th'])>=6:
        key=(x['frame'],int(float(x['y'])),int(float(x['x'])))
        if key not in on:
            c=[(abs(k[1]-key[1])+abs(k[2]-key[2]),k) for k in on if k[0]==key[0]]; key=min(c)[1] if c and min(c)[0]<6 else None
        cnt[(x['time'],'unregistered frame' if key is None else ('on an unboxed mine' if on[key] else 'not on a mine site'))]+=1
print('(5) thermal-made false answers:',dict(cnt))
