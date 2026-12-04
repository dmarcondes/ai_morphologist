"""Reviewer S round 2: thermal EXTENT of the warm object an answer sits on. For each answer (lab's full.pkl,
L>=0, radius r): peak = max of tau (sigma 1.5 smoothed) within max(r,4) px; level = midpoint between the peak and
the frame median of tau; area of the connected component of {tau >= level} containing the peak, inside a window
of +-8r (capped 150 px); ratio = sqrt(area/pi)/r = radius of the warm object in units of the answer's radius.
A mine's warm region ends near its rim; a person or a vehicle part belongs to a larger warm body."""
import pickle, numpy as np, sys
from scipy import ndimage as ndi
D='/lab'
full=pickle.load(open(D+'/work/r2/runs/final_r2/full.pkl','rb'))
def bdist(pts,boxes):
    y=pts[:,0:1]; x=pts[:,1:2]
    dy=np.maximum(np.maximum(boxes[None,:,0]-y,y-boxes[None,:,2]),0); dx=np.maximum(np.maximum(boxes[None,:,1]-x,x-boxes[None,:,3]),0)
    return np.hypot(dy,dx)
rows=[]
for fid,v in full.items():
    lw=np.load(f'{D}/data/{fid}/lwir.npy').astype(float)
    tau=lw[...,0]+lw[...,1]+lw[...,2]*np.clip((lw[...,1]-160)/60,0,1); tau=ndi.gaussian_filter(tau,1.5); med=np.median(tau)
    t=np.load(f'{D}/data/{fid}/frame_target.npz',allow_pickle=True); boxes=t['boxes'].astype(float)
    a=v['L']>=0; pts=np.c_[v['y'][a],v['x'][a]]; L=v['L'][a]; r=v['r'][a]
    inb=(bdist(pts,boxes)<=2).any(1) if len(boxes) and len(pts) else np.zeros(len(pts),bool)
    for (y,x),l,rr,b in zip(pts,L,r,inb):
        y=int(y); x=int(x); R=int(max(rr,4)); W=int(min(150,max(8*rr,30)))
        y0,y1,x0,x1=max(y-W,0),min(y+W+1,512),max(x-W,0),min(x+W+1,640); win=tau[y0:y1,x0:x1]
        ys,ye,xs,xe=max(y-R,0),min(y+R+1,512),max(x-R,0),min(x+R+1,640); loc=tau[ys:ye,xs:xe]
        py,px=np.unravel_index(np.argmax(loc),loc.shape); py+=ys; px+=xs; pk=tau[py,px]
        if pk<=med: rows.append((fid,y,x,l,rr,int(b),0.0,0)); continue
        lab,n=ndi.label(win>=(pk+med)/2); k=lab[py-y0,px-x0]; area=int((lab==k).sum())
        touch=int(((lab==k)[0,:].any() or (lab==k)[-1,:].any() or (lab==k)[:,0].any() or (lab==k)[:,-1].any()))
        rows.append((fid,y,x,l,rr,int(b),np.sqrt(area/np.pi)/rr,touch))
R=np.array([x[3:] for x in rows],float); on=R[:,2]==1
q=lambda a: ' '.join('%.2f'%z for z in np.percentile(a,[50,90,95,99,100]))
print('warm-object radius / answer radius, percentiles 50 90 95 99 max')
print(' answers in a box  (n=%d): %s'%(on.sum(),q(R[on,3])))
print(' answers on no box (n=%d): %s'%((~on).sum(),q(R[~on,3])))
for s,(a,b) in {'morning':(1,75),'noon':(76,158),'afternoon':(159,217)}.items():
    m=np.array([a<=int(x[0][1:])<=b for x in rows]); print(' ',s,'in a box:',q(R[m&on,3]),'| share > 3: %.3f'%(R[m&on,3]>3).mean(),'| no box share > 3: %.3f (n %d)'%((R[m&~on,3]>3).mean(),(m&~on).sum()))
for x in rows:
    if x[0]=='f0043': print('f0043',x[1],x[2],'score %.2f r %.1f inbox %d ratio %.2f touch %d'%x[3:])
o=np.argsort(-R[:,3])[:12]
print('largest ratios:'); [print('  ',rows[i][0],rows[i][1],rows[i][2],'score %.2f r %.1f inbox %d ratio %.2f touch %d'%rows[i][3:]) for i in o]
