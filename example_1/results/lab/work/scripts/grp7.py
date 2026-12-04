# grp7.py tag [local=1] [same=res] [cross=sig] [dzone=6] [null=bin] [delta=3.45] [kmin=3] : regions for all images from the cached grains of the final detector
# (work/gr7), with the functions of operators/final -> work/grp7_<tag>.pkl {(w,im): [(cy,cx,score,r,s,k)]}, and
# work/gr7_SA_<tag>.pkl {(w,im): (S, alive)}; prints the evaluation at several thresholds eps on the region score.
import sys, json, pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0,'operators/final'); sys.path.insert(0,'work/lab')
import operator as _o
import importlib.util
spec=importlib.util.spec_from_file_location('final_operator','operators/final/operator.py'); op=importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
from detect import C; from particles import particles, evidence; import groups
from evalreg import evaluate
tag=sys.argv[1]; local=(sys.argv[2]=='1') if len(sys.argv)>2 else True
same=sys.argv[3] if len(sys.argv)>3 else 'res'; cross=sys.argv[4] if len(sys.argv)>4 else 'sig'; dz=float(sys.argv[5]) if len(sys.argv)>5 else 6.0; null=sys.argv[6] if len(sys.argv)>6 else 'bin'; delta=float(sys.argv[7]) if len(sys.argv)>7 else 3.45
groups.KMIN=int(sys.argv[8]) if len(sys.argv)>8 else 3   # smallest group tested (the operator uses 3)
IM=['CC_recent','MLO_recent','CC_prior','MLO_prior']; WOMEN=[f'w{i:02d}' for i in range(1,39)]
def one(w):
    out={}
    for im in IM:
        z=np.load(f'work/gr7/{w}_{im}.npz'); o=z['o']; px=float(z['px']); off=z['off'].astype(float); q=float(z['q'])
        S,alive,_=particles(o,same=same,cross=cross)
        S=evidence(o,S,delta)
        Z=z['d']>=dz; g=alive&(S>=op.S_GROUP)&(o[:,C['dskin']]>=dz)
        P=(o[g][:,:2]-off+0.5)*px
        rg=groups.regions(P,S[g],Z,q,local=local,null=null)
        out[(w,im)]=([(r['cen'][0]/px-0.5+off[0],r['cen'][1]/px-0.5+off[1],-r['lp'],r['r'],r['s'],r['k']) for r in rg],S,alive)
    return out
if __name__=='__main__':
    with Pool(6) as p: res=p.map(one,WOMEN)
    allreg={}; SA={}
    for r in res:
        for k,(rg,S,al) in r.items(): allreg[k]=rg; SA[k]=(S,al)
    pickle.dump(allreg,open(f'work/grp7_{tag}.pkl','wb')); pickle.dump(SA,open(f'work/gr7_SA_{tag}.pkl','wb'))
    for eps in (0,0.5,1,1.5,2,3,4,6):
        ans={k:[(y,x,sc) for (y,x,sc,*_) in v if sc>=eps] for k,v in allreg.items() if 'recent' in k[1]}
        e=evaluate(ans,WOMEN)
        print(tag,'eps',eps,'missed',e['regions_missed'],'false',e['regions_false'],'women missed',len(e['women_missed']),e['women_missed'],'false',len(e['women_false']),
          '| regions on priors:',sum(sum(1 for r in v if r[2]>=eps) for k,v in allreg.items() if 'prior' in k[1]),flush=True)
