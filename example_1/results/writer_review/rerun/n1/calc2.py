import numpy as np, math, itertools
from scipy import ndimage as ndi
def disc(d):
    r=(d-1)/2; y,x=np.mgrid[:d,:d]-r
    return (x*x+y*y)<=(r+0.25)**2
D=disc(5); print('disc5 pixels',D.sum())
p=np.argwhere(D); print('delta_B max dist',max(math.dist(a,b) for a in p for b in p))
ANG=np.deg2rad(np.arange(0,360,15)); R=(4.0,5.0,6.0)
DY=np.rint(np.outer(R,np.sin(ANG))).astype(int); DX=np.rint(np.outer(R,np.cos(ANG))).astype(int)
pts=set(zip(DY.ravel(),DX.ravel())); print('ring sample points',DY.size,'distinct pixels',len(pts))
print('directions',len(ANG))
# blur of a disc of diameter d (mm) by G1 (sigma 1 px) at pixel a: continuous peak fraction 1-exp(-R^2/2)
for a in (0.07,0.0652):
    for d in (0.2,0.14):
        Rpx=d/2/a; print('px',a,'diam',d,'R px',round(Rpx,3),'cont disc peak frac',round(1-math.exp(-Rpx**2/2),3))
# discrete: disc digitised on supersampled grid then averaged into pixels, then gaussian sigma 1 px, peak / 1
for a in (0.07,):
    for d in (0.2,0.14):
        ss=21; n=15
        y,x=(np.mgrid[:n*ss,:n*ss]+0.5)/ss - n/2
        m=((x*a)**2+(y*a)**2 <= (d/2)**2).astype(float)
        pix=m.reshape(n,ss,n,ss).mean((1,3))
        g=ndi.gaussian_filter(pix,1.0)
        print('discrete (pixel-integrated disc centred on pixel) px',a,'d',d,'peak after G1',round(g.max(),3))
# sphere (projected thickness) instead of disc
for a in (0.07,):
    for d in (0.2,0.14):
        ss=21; n=15
        y,x=(np.mgrid[:n*ss,:n*ss]+0.5)/ss - n/2
        r2=(x*a)**2+(y*a)**2; t=np.sqrt(np.clip((d/2)**2-r2,0,None))/(d/2)
        pix=t.reshape(n,ss,n,ss).mean((1,3)); g=ndi.gaussian_filter(pix,1.0)
        print('sphere thickness, peak after G1 / max thickness',a,d,round(g.max(),3))
