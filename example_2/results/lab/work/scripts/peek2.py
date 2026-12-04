import sys, numpy as np
sys.path.insert(0,'work/lib'); import v1core
core=v1core.load('operators/v3/core.py','v3core'); R=core.RADII
fid=sys.argv[1]; d='data/%s/'%fid; rgb=np.load(d+'rgb.npy'); lw=np.load(d+'lwir.npy')
F=core.cue_fields2(rgb,lw); LP=core.cue_logp(F); cues=list(LP)
t=np.load(d+'frame_target.npz',allow_pickle=True); B=t['boxes']; C=[str(c) for c in t['classes']]
X=sum(LP.values()); p=core.peaks(X)
def nb(y,x,r,allscales=False):
    si=int(np.argmin(np.abs(R-r))); h=max(1,int(round(r/3))); y=int(y); x=int(x)
    sl=(slice(max(0,si-1),si+2),slice(max(0,y-h),y+h+1),slice(max(0,x-h),x+h+1))
    return [LP[k][sl].max() for k in cues]+[X[sl].max()]
print('cues',cues,'| per-scale bg check: 99.9% quantile of each cue lp field at scales 5,8,11:',{k:[round(float(np.percentile(LP[k][s],99.9)),1) for s in (5,8,11)] for k in cues})
for i,b in enumerate(B):
    rb=np.sqrt((b[2]-b[0]+1)*(b[3]-b[1]+1))/2
    print('GT %s rb=%4.1f c=(%3d,%3d) '%(C[i][:2]+C[i][3],rb,(b[0]+b[2])//2,(b[1]+b[3])//2),' '.join('%5.1f'%v for v in nb((b[0]+b[2])/2,(b[1]+b[3])/2,0.9*rb)))
inb=np.zeros(len(p),bool)
for b in B: inb|=(p[:,0]>=b[0]-2)&(p[:,0]<=b[2]+2)&(p[:,1]>=b[1]-2)&(p[:,1]<=b[3]+2)
for q in p[~inb][:8]:
    print('BG r=%4.1f c=(%3d,%3d)    '%(q[3],q[0],q[1]),' '.join('%5.1f'%v for v in nb(q[0],q[1],q[3])))
