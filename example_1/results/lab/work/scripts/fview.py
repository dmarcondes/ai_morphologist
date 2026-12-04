# fview.py out half w:im:cy:cx ... : per item two tiles of the image around (cy,cx): left = image alone; right = with the
# particles of the final pipeline (work/gr7, work/gr7_SA_KsigD.pkl): alive S>=ln12 (lime), alive -3<=S<ln12 (yellow),
# not alive with S>=-3 (red x), the target region (cyan contour), the paint (magenta contour), the groups of grp7_K (white circle,score).
import sys, pickle, math, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
SA=pickle.load(open('work/gr7_SA_KsigD.pkl','rb')); G=pickle.load(open('work/grp7_KsigD.pkl','rb'))
half=int(sys.argv[2]); items=sys.argv[3:]; fig,ax=plt.subplots(2,len(items),figsize=(7*len(items),14),squeeze=False)
for j,it in enumerate(items):
    w,im,cy,cx=it.split(':'); cy=int(cy); cx=int(cx)
    a=np.load(f'data/{w}/{im}.npy'); y0=max(cy-half,0); x0=max(cx-half,0); c=a[y0:cy+half,x0:cx+half]
    z=np.load(f'work/gr7/{w}_{im}.npz'); o=z['o']; px=float(z['px']); S,al=SA[(w,im)]
    tg=np.load(f'data/{w}/{im}_target.npz'); ext=(x0-.5,x0+c.shape[1]-.5,y0+c.shape[0]-.5,y0-.5)
    lo,hi=np.percentile(c,[1,99.9])
    for i in (0,1):
        ax[i,j].imshow(c,cmap='gray',vmin=lo,vmax=hi,extent=ext); ax[i,j].axis('off')
    A=ax[1,j]; ax[0,j].set_title(f'{it}  ({2*half*px:.0f} mm)')
    for key,col in (('region_mask','cyan'),('mc_mask','magenta')):
        mk=tg[key][y0:cy+half,x0:cx+half]
        if mk.any(): A.contour(np.arange(x0,x0+c.shape[1]),np.arange(y0,y0+c.shape[0]),mk.astype(float),[0.5],colors=col,linewidths=0.5)
    m=(abs(o[:,0]-cy)<half)&(abs(o[:,1]-cx)<half)&(S>=-3)
    for i in np.nonzero(m)[0]:
        if al[i]:
            col='lime' if S[i]>=math.log(12) else 'yellow'
            A.add_patch(plt.Circle((o[i,1],o[i,0]),5*2**o[i,2],fill=False,color=col,lw=0.6)); A.text(o[i,1]+6,o[i,0],f'{S[i]:.0f}',color=col,fontsize=6)
        else: A.plot(o[i,1],o[i,0],'x',color='red',ms=3,mew=0.5)
    for r in G[(w,im)]:
        if abs(r[0]-cy)<half and abs(r[1]-cx)<half and r[2]>=0:
            A.add_patch(plt.Circle((r[1],r[0]),r[3]/px,fill=False,color='white',lw=0.5,ls='--')); A.text(r[1],r[0]-r[3]/px,f'{r[2]:.1f}',color='white',fontsize=8)
    A.set_xlim(ext[0],ext[1]); A.set_ylim(ext[2],ext[3])
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=100)
