# vabs.py out w:im:k ... : target regions with grains alive under G (green), absorbed by H's cross-octave rule (red), S>=-3
import sys, pickle, numpy as np
sys.path.insert(0,'work/lab')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from tab4 import *
t=np.load('work/gr6_all.npy'); G=np.load('work/gr6_SA_G.npy'); H=np.load('work/gr6_SA_H.npy')
items=sys.argv[2:]; fig,ax=plt.subplots(1,len(items),figsize=(9*len(items),9))
for a_,it in zip(np.atleast_1d(ax),items):
    w,im,cy,cx,half=it.split(':'); cy=int(cy); cx=int(cx); half=int(half)
    a=np.load(f'data/{w}/{im}.npy'); y0=max(cy-half,0); x0=max(cx-half,0); c=a[y0:cy+half,x0:cx+half]
    lo,hi=np.percentile(c,[1,99.9]); a_.imshow(c,cmap='gray',vmin=lo,vmax=hi,extent=(x0-.5,x0+c.shape[1]-.5,y0+c.shape[0]-.5,y0-.5))
    m=(t[:,X['wi']]==int(w[1:]))&(t[:,X['ii']]==IM.index(im))&(abs(t[:,0]-cy)<half)&(abs(t[:,1]-cx)<half)&(G[:,0]>=-3)&(G[:,1]>0)
    for i in np.nonzero(m)[0]:
        col='lime' if H[i,1]>0 else 'red'
        a_.add_patch(plt.Circle((t[i,1],t[i,0]),6*2**t[i,X['oct']],fill=False,color=col,lw=0.6))
        a_.text(t[i,1]+7,t[i,0],f'{G[i,0]:.0f}',color=col,fontsize=6)
    a_.set_title(it); a_.axis('off')
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=110)
