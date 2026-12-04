import sys; sys.path.insert(0,'/lab/reviews')
from S1_C_common import *
from scipy.spatial import cKDTree
Sd={r['frame']:float(r['s']) for r in csv.DictReader(open('/tmp/S1/C_scale.tsv'),delimiter='\t')}
DB=[0,1,2,3,4,6,10,np.inf]; SB=[-8,-4,-2,-1,0]
TA=np.zeros((7,3),int); TB=np.zeros((4,3),int); dup=0
TCb=['none','<-8','[-8,-4)','[-4,-2)','[-2,-1)','[-1,0)','>=0(taken)']
TC={}; Drows=[]; foundIso=[0,0]; foundD=[]
cand=open('/tmp/S1/C_candidates.tsv','w'); cand.write('frame\ty\tx\tscore\td_over_s\tstatus\n')
def nearest(p,Q):
    if len(Q)==0: return np.full(len(p),np.inf)
    return cKDTree(Q).query(p)[0]
for fid in IDS:
    b,c,m,th=load(fid); s=Sd[fid]; ses=session(fid)
    A=m[m[:,2]>=0]; tp,pt=match(A[:,:2],A[:,2],b)
    unf=np.where(pt<0)[0]; fnd=np.where(pt>=0)[0]
    O=m[(m[:,2]>=-8)&(m[:,2]<0)]
    d=nearest(O[:,:2],A[:,:2])/s
    status=np.array(['non']*len(O),object)
    if len(unf) and len(O):
        D=box_dist(O[:,:2],b[unf]); best={}
        for i in range(len(O)):
            if D[i].min()<=2:
                j=unf[np.argmin(D[i])]; best.setdefault(j,[]).append(i)
        for j,L in best.items():
            L=sorted(L,key=lambda i:-O[i,2]); status[L[0]]='on'
            for i in L[1:]: status[i]='dup'
    if len(fnd) and len(O):
        Df=box_dist(O[:,:2],b[fnd]).min(1); status[(status=='non')&(Df<=2)]='non_onfound'
    for i in range(len(O)):
        cand.write(f'{fid}\t{O[i,0]:.0f}\t{O[i,1]:.0f}\t{O[i,2]:.3f}\t{d[i]:.3f}\t{status[i]}\n')
        if status[i]=='dup': dup+=1; continue
        k=min(np.searchsorted(DB,d[i],side='right')-1,6); l=np.searchsorted(SB,O[i,2],side='right')-1
        col=0 if status[i]=='non' else (2 if status[i]=='non_onfound' else 1)
        TA[k,col]+=1; TB[l,col]+=1
    # Table C
    if len(unf):
        Dall=box_dist(m[:,:2],b[unf])
        for jj,j in enumerate(unf):
            on=Dall[:,jj]<=2
            if not on.any(): k='none'
            else:
                sc=m[on,2].max()
                k='<-8' if sc<-8 else ('>=0(taken)' if sc>=0 else TCb[1+np.searchsorted(SB,sc,side='right')])
            key=('AP' if c[j].startswith('ap') else 'AT',ses); TC.setdefault(key,{q:0 for q in TCb}); TC[key][k]+=1
    # Table D
    fa=np.where(tp<0)[0]
    for i in fa:
        oth=np.delete(A[:,:2],i,0); dA=nearest(A[i:i+1,:2],oth)[0]/s
        dT=box_dist(A[i:i+1,:2],b).min()/s if len(b) else np.inf
        Drows.append((fid,A[i,0],A[i,1],A[i,2],dA,dT))
    for i in fnd:
        a=pt[i]; oth=np.delete(b,i,0)
        dT=box_dist(A[a:a+1,:2],oth).min()/s if len(oth) else np.inf
        foundIso[0]+=1; foundIso[1]+=dT>6
        oth=np.delete(A[:,:2],a,0); foundD.append(nearest(A[a:a+1,:2],oth)[0]/s)
cand.close()
lab=['[0,1)','[1,2)','[2,3)','[3,4)','[4,6)','[6,10)','[10,inf)']
print('Table A (non | on-unfound-target | on-already-found-target(counted separately, non-target) ) dup excluded',dup)
for l,r in zip(lab,TA): print(f'{l}\t{r[0]}\t{r[1]}\t{r[1]/max(r[0]+r[2],1):.4f}\t{r[2]}')
print('Table B')
for l,r in zip(['[-8,-4)','[-4,-2)','[-2,-1)','[-1,0)'],TB): print(f'{l}\t{r[0]}\t{r[1]}\t{r[1]/max(r[0]+r[2],1):.4f}\t{r[2]}')
print('Table C', TCb)
tot={q:0 for q in TCb}
for key in sorted(TC):
    print(key,[TC[key][q] for q in TCb]); 
    for q in TCb: tot[q]+=TC[key][q]
print('total',[tot[q] for q in TCb],sum(tot.values()))
for cl in ['AP','AT']: print(cl,[sum(TC[k][q] for k in TC if k[0]==cl) for q in TCb])
Dr=np.array([r[3:] for r in Drows])
print('Table D n',len(Dr)); print(' score pct',np.percentile(Dr[:,0],[0,25,50,75,100]).round(2))
print(' dA/s pct 0/10/25/50/75/90/100',np.percentile(Dr[:,1],[0,10,25,50,75,90,100]).round(2))
print(' dT/s pct',np.percentile(Dr[:,2],[0,10,25,50,75,90,100]).round(2),'isolated >6s',(Dr[:,2]>6).sum(), 'within 2px-ish <0.25s',(Dr[:,2]<0.25).sum())
print(' found targets: n',foundIso[0],'with answer >6s from every other box',foundIso[1],'; their dA/s pct',np.percentile(foundD,[10,25,50,75,90]).round(2), 'dA>6s',np.sum(np.array(foundD)>6))
print(' false dA>6s',(Dr[:,1]>6).sum())
with open('/tmp/S1/C_false_alarms.tsv','w') as f:
    f.write('frame\ty\tx\tscore\td_other_conf_over_s\td_nearest_box_over_s\n')
    for r in Drows: f.write('\t'.join(str(round(v,3)) if not isinstance(v,str) else v for v in r)+'\n')
with open('/tmp/S1/C_tables_AB.tsv','w') as f:
    f.write('bin\tnon\ton_unfound\tratio\ton_found\n')
    for l,r in zip(lab+['[-8,-4)','[-4,-2)','[-2,-1)','[-1,0)'],np.r_[TA,TB]): f.write(f'{l}\t{r[0]}\t{r[1]}\t{r[1]/max(r[0]+r[2],1):.4f}\t{r[2]}\n')
