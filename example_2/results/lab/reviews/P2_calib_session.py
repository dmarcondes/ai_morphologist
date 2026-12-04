"""Is the posterior on the same scale in every session? Share of boxed targets / unboxed mines / non-mines among the lab's objects
by bin of final log-odds L, per session (registered frames; one object per box: label 2; others in a box dropped)."""
import pickle, numpy as np
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
ses=lambda f: 0 if int(f[1:])<=75 else 1 if int(f[1:])<=158 else 2
R=np.array([(ses(f),l,L,Ls) for f,O in F.items() for l,L,Ls in zip(Lb[f],O['L'],O['L_sensor']) if l in (0,1,2)],float)
bins=[(-4,-3),(-3,-2),(-2,-1),(-1,0),(0,1),(1,2),(2,4)]
for col,nm in ((2,'final L'),(3,'L_sensor (before the spacing law)')):
    print('==',nm,': per bin  n | model posterior (mean) | boxed | unboxed mine | non-mine')
    for s,n in enumerate(('morning','noon','afternoon')):
        out=[]
        for a,b in bins:
            q=R[(R[:,0]==s)&(R[:,col]>=a)&(R[:,col]<b)]
            if len(q)==0: out.append(f'[{a},{b}) n=0'); continue
            pm=np.mean(1/(1+np.exp(-q[:,col])))
            out.append(f'[{a},{b}) n={len(q)} post {pm:.2f} | {np.mean(q[:,1]==2):.2f} {np.mean(q[:,1]==1):.2f} {np.mean(q[:,1]==0):.2f}')
        print(f'{n:9s}', ' ;  '.join(out))
