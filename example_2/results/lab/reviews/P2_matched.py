"""Thermal disc detection with the frame's own texture spectrum (prewhitened matched filter) against the plain disc-minus-annulus
contrast: rank of synthetic discs (c=+8, R = R_AT, same positions as P2_implant_evidence.py) and of the real AT boxes among the
frame's local maxima (non-maximum suppression at radius R). Scale R is GIVEN from the boxes: a measurement of the cue."""
import sys, numpy as np
from scipy.ndimage import gaussian_filter, median_filter, maximum_filter, uniform_filter
sys.path.insert(0,'reviews'); import P2_thermal_common as C
ts=C.ts()
def disc(R,shape):
    yy,xx=np.mgrid[:shape[0],:shape[1]]; yy=np.minimum(yy,shape[0]-yy); xx=np.minimum(xx,shape[1]-xx); return (np.hypot(yy,xx)<=R).astype(float)
def ranks(resp,R,pts):
    mx=(resp==maximum_filter(resp,size=int(2*R)+1)); ys,xs=np.nonzero(mx); v=resp[ys,xs]; o=np.argsort(-v); ys,xs=ys[o],xs[o]; out=[]
    for y,x in pts:
        k=np.nonzero(np.hypot(ys-y,xs-x)<=R+2)[0]; out.append(int(k[0])+1 if len(k) else 9999)
    return out,len(v)
res={'imp_K':[], 'imp_MF':[], 'box_K':[], 'box_MF':[], 'n':[]}
for fid in sys.argv[1:]:
    rgb,lw,boxes,cls,meta=C.load(fid)
    g=ts.thermal('therm_arclen',lw,fid)[0][...,0].astype(float); hp=g-median_filter(g,31,mode='reflect'); s=1.4826*np.median(np.abs(hp-np.median(hp)))
    at=[i for i,c in enumerate(cls) if c.startswith('at')]
    sz=np.median([np.sqrt((boxes[i][2]-boxes[i][0]+1)*(boxes[i][3]-boxes[i][1]+1)) for i in at]); R=(sz-4)/2
    rng=np.random.default_rng(7); pos=[]; k=0
    while len(pos)<6 and k<20000:
        k+=1; y,x=rng.uniform(3*R,512-3*R),rng.uniform(3*R,640-3*R)
        if all(np.hypot(y-(b[0]+b[2])/2,x-(b[1]+b[3])/2)>4*R for b in boxes) and all(np.hypot(y-p[0],x-p[1])>4*R for p in pos): pos.append((y,x))
    yy,xx=np.mgrid[:512,:640]; d=np.zeros_like(g)
    for y,x in pos: d[np.hypot(yy-y,xx-x)<=R]=1
    im=np.clip(g+8*s*gaussian_filter(d,2),0,255).round()
    # (a) disc mean minus annulus mean (1.3R..2R), absolute
    Fd=np.fft.rfft2(disc(R,im.shape)); Fa=np.fft.rfft2(disc(2*R,im.shape)-disc(1.3*R,im.shape)); Fi=np.fft.rfft2(im)
    K=np.abs(np.fft.irfft2(Fi*np.conj(Fd),im.shape)/disc(R,im.shape).sum()-np.fft.irfft2(Fi*np.conj(Fa),im.shape)/(disc(2*R,im.shape)-disc(1.3*R,im.shape)).sum())
    # (b) prewhitened matched filter for a blurred disc of radius R: template T, spectrum S of the frame (smoothed periodogram of the windowed, mean-removed frame)
    w=np.outer(np.hanning(512),np.hanning(640)); P=np.abs(np.fft.fft2((im-im.mean())*w))**2; P=np.fft.fftshift(uniform_filter(np.fft.fftshift(P),9,mode='wrap'))+1e-6*P.mean()
    T=gaussian_filter(disc(R,im.shape),2,mode='wrap'); FT=np.fft.fft2(T); FI=np.fft.fft2(im-median_filter(im,int(8*R)|1,mode='reflect'))
    MF=np.abs(np.real(np.fft.ifft2(FI*np.conj(FT)/P)))
    bc=[((b[0]+b[2])/2,(b[1]+b[3])/2) for i,b in enumerate(boxes) if cls[i].startswith('at')]
    for name,resp in (('K',K),('MF',MF)):
        r,n=ranks(resp,R,pos); res['imp_'+name]+=r
        r2,_=ranks(resp,R+5,bc); res['box_'+name]+=r2   # boxes: allow the registration shift (5 px more)
    res['n'].append(n); print(fid,'R',round(R,1),'imp K',ranks(K,R,pos)[0],'imp MF',ranks(MF,R,pos)[0],flush=True)
for k in ('imp_K','imp_MF','box_K','box_MF'):
    a=np.array(res[k]); print(k,'n',len(a),'median rank',np.median(a),' share top6:',(a<=6).mean().round(2),' top10:',(a<=10).mean().round(2),' top20:',(a<=20).mean().round(2))
print('local maxima per frame (median):',np.median(res['n']))
