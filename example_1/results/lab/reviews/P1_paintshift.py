"""Is the paint registered to the image? For one image: mean white top-hat under the paint as a function of an integer
shift (dy,dx) of the paint, within +-R px. Prints the best shift, its value, the value at shift 0 and the robust z of the peak."""
import numpy as np, sys, json
from scipy import ndimage as ndi
def shiftmap(w,im,R=40,min_d=0.0):
    I=np.load(f'data/{w}/{im}.npy').astype(np.float32)
    t=np.load(f'data/{w}/{im}_target.npz'); pm=t['mc_mask']
    if not pm.any(): return None
    ys,xs=np.nonzero(pm)
    y0=max(0,ys.min()-R-20); y1=min(I.shape[0],ys.max()+R+20); x0=max(0,xs.min()-R-20); x1=min(I.shape[1],xs.max()+R+20)
    S=ndi.gaussian_filter(I,0.7)
    # top-hat computed only near paint: use bounding box
    c=S[y0:y1,x0:x1]
    th=c-ndi.grey_opening(c,size=(9,9))
    # normalise by local robust scale
    sc=1.4826*np.median(np.abs(th-np.median(th)))+1e-6
    th=np.minimum(th/sc,30)
    ys=ys-y0; xs=xs-x0
    out=np.zeros((2*R+1,2*R+1),np.float32)
    H,W=th.shape
    for i,dy in enumerate(range(-R,R+1)):
        for j,dx in enumerate(range(-R,R+1)):
            yy=ys+dy; xx=xs+dx; ok=(yy>=0)&(yy<H)&(xx>=0)&(xx<W)
            out[i,j]=th[yy[ok],xx[ok]].mean()
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        w,im=a.split(':'); R=40
        m=shiftmap(w,im,R)
        i,j=np.unravel_index(m.argmax(),m.shape)
        z=(m.max()-np.median(m))/(1.4826*np.median(np.abs(m-np.median(m)))+1e-9)
        z0=(m[R,R]-np.median(m))/(1.4826*np.median(np.abs(m-np.median(m)))+1e-9)
        print(w,im,'best shift (dy,dx)=',(i-R,j-R),'val %.2f z %.1f | at 0: %.2f z %.1f'%(m.max(),z,m[R,R],z0))
