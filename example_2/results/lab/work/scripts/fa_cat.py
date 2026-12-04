"""categorise false alarms of a run at its threshold: inside a (taken) box = duplicate; within one box-size of a box
= fragment/echo; elsewhere = clutter or unannotated object. python3 fa_cat.py run [thr]"""
import sys, numpy as np, glob, os
sys.path.insert(0,'work/lib'); import evalmines
run=sys.argv[1]; P=np.load('work/runs/%s/pred.npz'%run); thr=float(sys.argv[2]) if len(sys.argv)>2 else None
cat={'dup_inside':0,'near_box':0,'far':0}; far=[]
for f in sorted(os.path.basename(p) for p in glob.glob('data/f*')):
    t=np.load('data/%s/frame_target.npz'%f,allow_pickle=True); B=t['boxes'].astype(float)
    r=evalmines.count(P[f],float(P[f+'_thr']) if thr is None else thr,B,t['classes'])
    for (y,x,s),a in zip(r['kept'],r['assign']):
        if a>=0: continue
        if len(B):
            ins=((y>=B[:,0]-2)&(y<=B[:,2]+2)&(x>=B[:,1]-2)&(x<=B[:,3]+2)).any()
            h=B[:,2]-B[:,0]+1; w=B[:,3]-B[:,1]+1
            near=((y>=B[:,0]-h)&(y<=B[:,2]+h)&(x>=B[:,1]-w)&(x<=B[:,3]+w)).any()
        else: ins=near=False
        k='dup_inside' if ins else ('near_box' if near else 'far'); cat[k]+=1
        if k=='far': far.append((s,f,y,x))
print(cat); import pickle; pickle.dump(far,open('work/fa_far_%s.pkl'%run,'wb'))
