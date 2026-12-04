"""Scale-free spacing evidence from the operator's own answers (organiser_runs/round_1/outputs): d0 = median nearest-neighbour distance
among the answer points of the frame; rho = (distance to the nearest OTHER answer point) / d0.
rho for: answers that found a box, answers that found none (split: on an unboxed mine site of the map / elsewhere), and missed targets (box centre)."""
import numpy as np, os, sys, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L
onsite={}
for r in csv.DictReader(open('/tmp/revP/map/false_answers_vs_map.csv')):
    onsite[(r['frame'],int(float(r['y'])),int(float(r['x'])))]=(r['within_0p5AT']=='1')
T=[];F_on=[];F_off=[];F_unk=[];M=[]; nfr=0
for i in sorted(os.listdir(f'{L}/data')):
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); b=t['boxes']
    o=np.load(f'{L}/organiser_runs/round_1/outputs/{i}.npz'); pts,found,used=match(b,o['mines'],float(o['threshold']))
    if len(pts)<4: continue
    nfr+=1
    P=pts[:,:2]; D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1)); np.fill_diagonal(D,np.inf); nn=D.min(1); d0=np.median(nn)
    for j in range(len(P)):
        rho=nn[j]/d0
        if used[j]: T.append(rho)
        else:
            k=(i,int(P[j,0]),int(P[j,1]))
            (F_unk if k not in onsite else F_on if onsite[k] else F_off).append(rho)
    for k in np.where(found<0)[0]:
        c=np.array([(b[k,0]+b[k,2])/2,(b[k,1]+b[k,3])/2]); M.append(np.hypot(*(P-c).T).min()/d0)
print('frames with >=4 answers:',nfr)
for n,v in [('answers on a box',T),('false answers on an unboxed mine site',F_on),('false answers elsewhere (not a mine site)',F_off),('false answers, frame not registered',F_unk),('missed targets (to nearest answer)',M)]:
    v=np.array(v); print('%-42s n=%4d  rho quantiles 5/25/50/75/95/99: %s   share rho>1.6: %.3f   >2: %.3f  >2.5: %.3f'%(n,len(v),np.round(np.percentile(v,[5,25,50,75,95,99]),2),(v>1.6).mean(),(v>2).mean(),(v>2.5).mean()))
