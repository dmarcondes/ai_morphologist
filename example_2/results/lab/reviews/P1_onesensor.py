"""Answers of the lab's operator (from its own candidate table work/tables/cands_final3.pkl, run final_r1d) split by which sensor
carries the evidence: how many are targets, how many false. Matching: answer point = object's founder (ob[:, :2]), score ob[:,3]>=0."""
import pickle, numpy as np, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_panel import match, L
d=pickle.load(open(f'{L}/work/tables/cands_final3.pkl','rb'))
rows=[]
for i,x in d.items():
    t=np.load(f'{L}/data/{i}/frame_target.npz',allow_pickle=True); tod=json.load(open(f'{L}/data/{i}/frame.json'))['time_of_day']
    ob=x['ob']; cand=x['cand']; U=x['U']; lo=x['lo']
    ans=ob[ob[:,2]>=0]
    pts=np.c_[ans[:,0],ans[:,1],ans[:,2]]
    p,found,used=match(t['boxes'],pts,0.0)
    for j in range(len(p)):
        k=np.argmin((cand[:,0]-p[j,0])**2+(cand[:,1]-p[j,1])**2+ (lo-p[j,2])**2*1e-6)
        rows.append((i,tod,used[j],U[k,0],U[k,1],U[k,2],p[j,2],cand[k,2]))
R=np.array([(r[2],r[3],r[4],r[5],r[6]) for r in rows],float); tod=np.array([r[1] for r in rows])
print('answers',len(R),'targets',int(R[:,0].sum()),'false',int((1-R[:,0]).sum()))
def line(n,m): print('%-34s answers %4d  targets %4d  false %3d  (false share %.2f)'%(n,m.sum(),R[m,0].sum(),(1-R[m,0]).sum(),(1-R[m,0]).sum()/max(m.sum(),1)))
uv,ut=R[:,1],R[:,2]
line('u_V < 2 (no visible evidence)',uv<2); line('2 <= u_V < 4',(uv>=2)&(uv<4)); line('4 <= u_V < 6',(uv>=4)&(uv<6)); line('u_V >= 6',uv>=6)
line('u_Th < 2 (no thermal evidence)',ut<2); line('u_Th>=2',ut>=2)
line('u_V<4 and u_Th>=6 (thermal-made)',(uv<4)&(ut>=6)); line('u_V>=6 and u_Th<2 (visible-made)',(uv>=6)&(ut<2)); line('both >= 4',(uv>=4)&(ut>=4))
for s in ['morning','noon','afternoon']:
    line(s+': u_V<4',(tod==s)&(uv<4)); line(s+': u_V>=4',(tod==s)&(uv>=4))
