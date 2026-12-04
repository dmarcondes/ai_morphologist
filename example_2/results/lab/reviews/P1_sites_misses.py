"""(a) Is the answers' own spacing d0 a scale? d0 = median NN distance among the operator's answers (>=4), against the frame's median AT box size.
(b) The operator's misses per PHYSICAL mine (site of the session map /tmp/revP/map/maps.pkl; assign[frame][k] = site of box k)."""
import pickle, numpy as np, os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L
M=pickle.load(open('/tmp/revP/map/maps.pkl','rb'))
ratio=[]; per=collections.defaultdict(lambda:[0,0,collections.Counter()])
for i in sorted(os.listdir(f'{L}/data')):
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); tod=json.load(open(f'{L}/data/{i}/frame.json'))['time_of_day']
    b=t['boxes']; cl=[str(c) for c in t['classes']]; at=np.array([c.startswith('at') for c in cl])
    o=np.load(f'{L}/organiser_runs/round_1/outputs/{i}.npz'); pts,found,used=match(b,o['mines'],float(o['threshold']))
    if len(pts)>=4 and at.any():
        P=pts[:,:2]; D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1)); np.fill_diagonal(D,np.inf)
        s=np.median(np.sqrt((b[at,2]-b[at,0]+1)*(b[at,3]-b[at,1]+1))); ratio.append((np.median(D.min(1))/(s-4),s))
    if i in M[tod]['assign']:
        for k,site in enumerate(M[tod]['assign'][i]):
            if site<0: continue
            e=per[(tod,int(site))]; e[0]+=1; e[1]+=int(found[k]<0); e[2][cl[k]]+=1
r=np.array(ratio)
print('(a) d0 / (median AT box size - 4 px): n=%d  median %.2f  IQR %.2f-%.2f  5-95%% %.2f-%.2f ; log-corr of d0 with size %.3f'%(len(r),np.median(r[:,0]),*np.percentile(r[:,0],[25,75,5,95]),np.corrcoef(np.log(r[:,0]*(r[:,1]-4)),np.log(r[:,1]-4))[0,1]))
print('(b) misses per physical mine (registered frames):')
tot=sum(v[1] for v in per.values()); print('   misses in registered frames:',tot,' physical mines with a box somewhere:',len(per))
rows=sorted(per.items(),key=lambda kv:-kv[1][1]); c=0
for (tod,site),(n,m,cls) in rows[:14]:
    c+=m; print('   %-9s site %2d  %-22s boxed %2d  missed %2d (%.2f)   cumulative share of misses %.2f'%(tod,site,cls.most_common(1)[0][0],n,m,m/n,c/tot))
