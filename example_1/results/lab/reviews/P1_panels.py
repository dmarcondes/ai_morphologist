"""Several crops side by side, each with the paint (red), the target outline (yellow), the operator's regions (green) and
the operator's calcifications at or above its threshold (cyan circles), on the raw image (grey window 1st-99.9th
percentile of the crop).   python reviews/P1_panels.py out.png "title" w18:CC_recent:1438:2048:200 w18:CC_prior:1672:2874:200 ...
A panel spec ending in ':raw' is drawn without any overlay."""
import numpy as np, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
D='data'; O='organiser_runs/round_1/outputs'
def panel(a,spec):
    p=spec.split(':'); raw=p[-1]=='raw'; w,im,cy,cx,h=p[0],p[1],int(p[2]),int(p[3]),int(p[4])
    I=np.load(f'{D}/{w}/{im}.npy',mmap_mode='r'); y0,y1,x0,x1=max(0,cy-h),min(I.shape[0],cy+h),max(0,cx-h),min(I.shape[1],cx+h)
    c=np.asarray(I[y0:y1,x0:x1],float); lo,hi=np.percentile(c,[1,99.9])
    a.imshow(c,cmap='gray',vmin=lo,vmax=hi,extent=(x0,x1,y1,y0),interpolation='nearest'); a.set_title(f'{w} {im} ({cy},{cx})'+(' raw' if raw else ''),fontsize=9); a.tick_params(labelsize=6)
    if raw: return
    t=np.load(f'{D}/{w}/{im}_target.npz'); o=np.load(f'{O}/{w}/{im}.npz'); X,Y=np.arange(x0,x1)+.5,np.arange(y0,y1)+.5
    for m,col,lw in ((t['mc_mask'][y0:y1,x0:x1],'r',0.6),(t['region_mask'][y0:y1,x0:x1],'y',1.0),(o['region_labels'][y0:y1,x0:x1]>0,'lime',1.0)):
        if m.any() and not m.all(): a.contour(X,Y,m,[0.5],colors=col,linewidths=lw)
    mc=o['mc']
    if len(mc):
        s=(mc[:,0]>=y0)&(mc[:,0]<y1)&(mc[:,1]>=x0)&(mc[:,1]<x1)&(mc[:,2]>=float(o['mc_threshold']))
        a.scatter(mc[s,1]+.5,mc[s,0]+.5,s=90,facecolors='none',edgecolors='cyan',linewidths=0.7)
if __name__=='__main__':
    out,title,specs=sys.argv[1],sys.argv[2],sys.argv[3:]; n=len(specs); nc=min(n,4); nr=(n+nc-1)//nc
    fig,ax=plt.subplots(nr,nc,figsize=(5*nc,5.2*nr),squeeze=False)
    for a in ax.ravel(): a.axis('off')
    for a,s in zip(ax.ravel(),specs): a.axis('on'); panel(a,s)
    fig.suptitle(title,fontsize=10); plt.tight_layout(); plt.savefig(out,dpi=75); plt.close()
