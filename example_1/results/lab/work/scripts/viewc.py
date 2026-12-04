# crop with candidates: python viewc.py w im cy cx half out [umin] [canddir]
import numpy as np, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def view(w,im,cy,cx,h,out,umin=4.0,cd='work/cand'):
    a=np.load(f'data/{w}/{im}.npy'); t=np.load(f'data/{w}/{im}_target.npz'); c=np.load(f'{cd}/{w}_{im}.npz')['c']
    y0=max(0,cy-h); x0=max(0,cx-h); y1=min(a.shape[0],cy+h); x1=min(a.shape[1],cx+h)
    cr=a[y0:y1,x0:x1].astype(float); lo,hi=np.percentile(cr,[0.5,99.95])
    fig,ax=plt.subplots(1,2,figsize=(24,12))
    for k in range(2): ax[k].imshow(cr,cmap='gray',vmin=lo,vmax=hi,interpolation='nearest'); ax[k].axis('off')
    if t['mc_mask'][y0:y1,x0:x1].any(): ax[1].contour(t['mc_mask'][y0:y1,x0:x1],[0.5],colors='c',linewidths=0.7)
    rm=t['region_mask'][y0:y1,x0:x1]
    if rm.any() and not rm.all(): ax[1].contour(rm,[0.5],colors='r',linewidths=0.7)
    s=(c[:,0]>=y0)&(c[:,0]<y1)&(c[:,1]>=x0)&(c[:,1]<x1)&(c[:,3]>=umin)
    for r in c[s]:
        col='yellow' if r[3]>=8 else ('orange' if r[3]>=6 else 'magenta')
        ax[1].add_patch(plt.Circle((r[1]-x0,r[0]-y0),4+3*2**r[2],fill=False,color=col,lw=0.8))
        ax[1].text(r[1]-x0+6,r[0]-y0-4,f'{r[3]:.0f}',color=col,fontsize=7)
    ax[0].set_title(f'{w} {im} y{y0}-{y1} x{x0}-{x1}'); plt.tight_layout(); plt.savefig(out,dpi=50); plt.close()
if __name__=='__main__':
    view(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6],float(sys.argv[7]) if len(sys.argv)>7 else 4.0, sys.argv[8] if len(sys.argv)>8 else 'work/cand')
