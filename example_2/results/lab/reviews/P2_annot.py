"""Boxed vs unboxed mines among the lab's objects: do the lab's own evidences tell them apart? (full.pkl, labels.pkl)"""
import pickle, numpy as np
F=pickle.load(open('work/r2/runs/final_r2/full.pkl','rb')); Lb=pickle.load(open('work/r2/runs/final_r2/labels.pkl','rb'))
def auc(a,b):
    from scipy.stats import rankdata
    r=rankdata(np.r_[a,b]); return (r[:len(a)].sum()-len(a)*(len(a)+1)/2)/(len(a)*len(b))
rows=[]
for f,O in F.items():
    i=int(f[1:]); s=0 if i<=75 else 1 if i<=158 else 2; l=Lb[f]
    for k in range(len(l)):
        rows.append((s,l[k],O['L'][k],O['L_sensor'][k],O['U'][k,0],O['U'][k,1],O['r'][k]))
R=np.array(rows)
for s,name in enumerate(('morning','noon','afternoon')):
    q=R[R[:,0]==s]
    for cond,lab in (((q[:,2]>=0),'answered (L>=0)'),((q[:,2]>=-3),'L>=-3')):
        b=q[cond&(q[:,1]==2)]; u=q[cond&(q[:,1]==1)]; n=q[cond&(q[:,1]==0)]
        print(f'{name:9s} {lab:16s} boxed {len(b):4d} unboxed {len(u):3d} nonmine {len(n):3d} | medians vV {np.median(b[:,4]):.1f}/{np.median(u[:,4]):.1f}/{np.median(n[:,4]):.1f}  vTh {np.median(b[:,5]):.1f}/{np.median(u[:,5]):.1f}/{np.median(n[:,5]):.1f}  r {np.median(b[:,6]):.1f}/{np.median(u[:,6]):.1f}/{np.median(n[:,6]):.1f} | AUC boxed-vs-unboxed vV {auc(b[:,4],u[:,4]):.2f} vTh {auc(b[:,5],u[:,5]):.2f} r {auc(b[:,6],u[:,6]):.2f} L {auc(b[:,2],u[:,2]):.2f}')
# answered unboxed mines: evidence profile
a=R[(R[:,2]>=0)&(R[:,1]==1)]
print('answered unboxed:',len(a),'vV<2:',(a[:,4]<2).sum(),'vV 2-6:',((a[:,4]>=2)&(a[:,4]<6)).sum(),'vV>=6:',(a[:,4]>=6).sum(),'| L<1:',(a[:,2]<1).sum(),'L 1-3:',((a[:,2]>=1)&(a[:,2]<3)).sum(),'L>=3:',(a[:,2]>=3).sum(), '| raised by spacing (L_sensor<0):',(a[:,3]<0).sum())
a=R[(R[:,2]>=0)&(R[:,1]==0)]
print('answered non-mine:',len(a),'vV<2:',(a[:,4]<2).sum(),'vV 2-6:',((a[:,4]>=2)&(a[:,4]<6)).sum(),'vV>=6:',(a[:,4]>=6).sum(),'| L<1:',(a[:,2]<1).sum(),'L 1-3:',((a[:,2]>=1)&(a[:,2]<3)).sum(),'L>=3:',(a[:,2]>=3).sum(), '| raised by spacing:',(a[:,3]<0).sum(),'| r<=3:',(a[:,6]<=3).sum())
