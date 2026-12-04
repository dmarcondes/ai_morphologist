"""E2: w13 CC_recent false region at the chest-wall corner: overview and crop, with answers and the breast mask edge."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
a=np.load('data/w13/CC_recent.npy').astype(float); o=np.load('organiser_runs/round_2/outputs/w13/CC_recent.npz')
mc=o['mc']; ans=mc[mc[:,2]>=o['mc_threshold']]; lab=o['region_labels']
fig,ax=plt.subplots(1,3,figsize=(18,7))
ax[0].imshow(a[::8,::8],cmap='gray',vmin=np.percentile(a,1),vmax=np.percentile(a,99.5)); ax[0].contour(lab[::8,::8]>0,[0.5],colors='r'); ax[0].set_title('w13 CC_recent (1/8)')
y0,y1,x0,x1=2850,3330,0,480; c=a[y0:y1,x0:x1]
for k,ov in ((1,False),(2,True)):
    ax[k].imshow(c,cmap='gray',vmin=np.percentile(c,1),vmax=np.percentile(c,99.5),extent=(x0,x1,y1,y0))
    if ov:
        ax[k].contour(np.arange(x0,x1),np.arange(y0,y1),lab[y0:y1,x0:x1]>0,[0.5],colors='r')
        s=(ans[:,0]>=y0)&(ans[:,0]<y1)&(ans[:,1]<x1); ax[k].plot(ans[s,1],ans[s,0],'o',mfc='none',mec='r',ms=6)
        s=(mc[:,0]>=y0)&(mc[:,0]<y1)&(mc[:,1]<x1)&(mc[:,2]<o['mc_threshold']); ax[k].plot(mc[s,1],mc[s,0],'.',c='c',ms=3)
    ax[k].set_title(f'crop y {y0}-{y1}, x {x0}-{x1} (34 mm)')
plt.tight_layout(); plt.savefig('/tmp/reviewE2/mine/w13_corner.png',dpi=80)
