"""Reviewer S round 2: is the SURROUND of an answered object ground? For every answer of the final operator
(lab's full.pkl: y, x, L>=0, r) the median Mahalanobis distance, in the frame's own colour law (robust mean and
covariance of the frame's pixels), of the pixels of the annulus 1.3r..2.2r (at least 1.5 px wide) around it.
A mine lies on the ground, so its surround is ground; a head on shoulders or a part of a vehicle is not."""
import pickle, numpy as np, sys
D='/lab'
full=pickle.load(open(D+'/work/r2/runs/final_r2/full.pkl','rb'))
def bdist(pts,boxes):
    y=pts[:,0:1]; x=pts[:,1:2]
    dy=np.maximum(np.maximum(boxes[None,:,0]-y,y-boxes[None,:,2]),0); dx=np.maximum(np.maximum(boxes[None,:,1]-x,x-boxes[None,:,3]),0)
    return np.hypot(dy,dx)
yy,xx=np.mgrid[0:512,0:640]
rows=[]
for fid,v in full.items():
    rgb=np.load(f'{D}/data/{fid}/rgb.npy').astype(float); P=rgb.reshape(-1,3)
    mu=np.median(P,0); C=np.cov((P[::7]-mu).T); Ci=np.linalg.inv(C)
    d2=np.einsum('ij,jk,ik->i',P-mu,Ci,P-mu).reshape(512,640); dm=np.sqrt(d2)
    t=np.load(f'{D}/data/{fid}/frame_target.npz',allow_pickle=True); boxes=t['boxes'].astype(float)
    a=v['L']>=0; pts=np.c_[v['y'][a],v['x'][a]]; L=v['L'][a]; r=v['r'][a]
    inb=(bdist(pts,boxes)<=2).any(1) if len(boxes) and len(pts) else np.zeros(len(pts),bool)
    for (y,x),l,rr,b in zip(pts,L,r,inb):
        rho=np.hypot(yy-y,xx-x); m=(rho>=1.3*rr)&(rho<=max(2.2*rr,1.3*rr+1.5))
        m2=(rho>=2.2*rr)&(rho<=3.5*rr)
        rows.append((fid,y,x,l,rr,int(b),np.median(dm[m]),np.median(dm[m2]) if m2.any() else np.nan, np.percentile(dm,99)))
R=np.array([x[3:] for x in rows],float)
on=R[:,2]==1
print('answers',len(R),'in a box',int(on.sum()))
for nm,k in (('surround 1.3r-2.2r',3),('outer surround 2.2r-3.5r',4)):
    print(nm,': answers in a box: median %.2f, 95%% %.2f, 99%% %.2f, max %.2f'%(np.median(R[on,k]),*np.percentile(R[on,k],[95,99]),R[on,k].max()),
          '| not in a box: median %.2f, 95%% %.2f, max %.2f'%(np.median(R[~on,k]),np.percentile(R[~on,k],95),R[~on,k].max()))
o=np.argsort(-R[:,3])[:15]
print('largest surround distances: frame y x score r inbox d_surround d_outer')
for i in o: print(' ',rows[i][0],int(rows[i][1]),int(rows[i][2]),'%.2f'%rows[i][3],'%.1f'%rows[i][4],rows[i][5],'%.2f'%rows[i][6],'%.2f'%rows[i][7])
i43=[i for i,x in enumerate(rows) if x[0]=='f0043']
for i in i43: print('f0043:',int(rows[i][1]),int(rows[i][2]),'score %.2f r %.1f inbox %d d_surround %.2f d_outer %.2f'%rows[i][3:8])
