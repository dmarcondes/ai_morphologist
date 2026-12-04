"""misses (AP/AT) at fixed numbers of answers-on-no-box, for several scores on the same objects: python3 roc.py CACHE RUN"""
import sys, pickle, numpy as np, glob, os
sys.path.insert(0,'work/lib'); import evalmines
def curve(preds, T, targets=(45,90,150,250)):
    allv=np.sort(np.concatenate([p[:,2] for p in preds.values()]))[::-1]; out=[]
    for fa_t in targets:
        lo,hi=0,min(len(allv)-1,6000)
        while hi-lo>1:
            mid=(lo+hi)//2; th=allv[mid]; fa=sum(evalmines.count(preds[f],th,T[f][0],T[f][1])['fa'] for f in preds)
            if fa>fa_t: hi=mid
            else: lo=mid
        th=allv[lo]; a=b=c=0
        for f in preds:
            r=evalmines.count(preds[f],th,T[f][0],T[f][1]); a+=r['ap_miss']; b+=r['at_miss']; c+=r['fa']
        out.append('FA %d: %d/%d'%(c,a,b))
    return '   '.join(out)
if __name__=='__main__':
    cache,run=sys.argv[1:3]
    C=pickle.load(open('work/r2/cache/%s.pkl'%cache,'rb'))['objs']; F=pickle.load(open('work/r2/runs/%s/fit.pkl'%run,'rb'))['fits']
    T={f:(lambda t:(t['boxes'],t['classes']))(np.load('data/%s/frame_target.npz'%f,allow_pickle=True)) for f in C}
    mk=lambda fn:{f:np.column_stack([C[f]['y'],C[f]['x'],fn(f)]) for f in C}
    print('model L         :',curve(mk(lambda f:F[f]['L']),T))
    print('uV + uT         :',curve(mk(lambda f:F[f]['U'].sum(1)),T))
    print('0.9uV + 0.8uT   :',curve(mk(lambda f:0.9*F[f]['U'][:,0]+0.8*F[f]['U'][:,1]),T))
    print('uV only         :',curve(mk(lambda f:F[f]['U'][:,0]),T))
    D=pickle.load(open('work/tables/cands_final3.pkl','rb'))
    print('r1 objects, L   :',curve({f:D[f]['ob'][:,:3] for f in D},T))
    print('r1 cands uV+uT  :',curve({f:np.column_stack([D[f]['cand'][:,0],D[f]['cand'][:,1],D[f]['U'][:,:2].sum(1)]) for f in D},T),' (candidates, no object rule: duplicates count)')
