import sys, numpy as np
sys.path.insert(0,'work/lab')
from det1 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
w,im,cy,cx=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
a=np.load(f'data/{w}/{im}.npy').astype(np.float32)
m=breast_mask(a); oc=octave_maps(a,m,n_oct=1)
z=oc[0]['z']; t=oc[0]['t']; h=30
sl=(slice(cy-h,cy+h),slice(cx-h,cx+h))
fig,ax=plt.subplots(1,4,figsize=(28,7))
ax[0].imshow(a[sl],cmap='gray',interpolation='nearest'); 
i1=ax[1].imshow(z[sl],cmap='gray',vmin=-3,vmax=10,interpolation='nearest'); ax[1].set_title('z')
ax[2].imshow((z-t)[sl],cmap='gray',vmin=-3,vmax=10,interpolation='nearest'); ax[2].set_title('B')
ax[3].imshow(t[sl],cmap='gray',vmin=-3,vmax=10,interpolation='nearest'); ax[3].set_title('t')
plt.tight_layout(); plt.savefig(sys.argv[5],dpi=45)
np.set_printoptions(linewidth=250,precision=0,suppress=True)
print(z[cy-8:cy+9,cx-8:cx+9])
